# -*- coding: utf-8 -*-
"""回切收益评估：随机抽样数学卷，用当前开关（PARSE_QEDGE=1 / PARSE_SECT=1）重解析，
与库内现有题对比：题数、串题数、尾含小节标题数、平均题干长度、短残题数。
用法：python _recut_gain.py 500          # 追加写 CSV，已跑的跳过
      python _recut_gain.py 500 7        # 指定 seed
"""
import sys, os, re, csv, time, random
sys.path.insert(0, r'E:\jin\netclass')
import db, parser

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 2026
OUT = r'E:\jin\netclass\data\export\回切收益_抽样_20261213.csv'
QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')

def is_mix(stem):
    ne = [x.strip() for x in (stem or '').split('\n') if x.strip()]
    if len(ne) < 2:
        return False
    try:
        num = int(re.match(u'^\\s*(\\d{1,4})', ne[0]).group(1))
    except Exception:
        num = 0
    for ln in ne[1:]:
        m = QNO.match(ln)
        if not m:
            continue
        n2 = int(m.group(1)); body = m.group(2)
        if len(body) < 18 or len(ln) > 90:
            continue
        if u'：' in body[:6] or u':' in body[:6]:
            continue
        if not (n2 < num or n2 - num >= 50):
            continue
        if SRC.search(body) or START.match(body):
            return True
    return False

def tail_sect(stem):
    ne = [x.strip() for x in (stem or '').split('\n') if x.strip()]
    return bool(ne) and parser._sect_break(ne[-1])

def metrics(qs):
    n = len(qs)
    st = [q.get('stem') or '' for q in qs]
    return (n, sum(1 for s in st if is_mix(s)), sum(1 for s in st if tail_sect(s)),
            (sum(len(s) for s in st) // n) if n else 0, sum(1 for s in st if len(s.strip()) < 10))

done = set()
if os.path.exists(OUT):
    with open(OUT, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            done.add(int(r['rid']))
print('已跑 %d 卷' % len(done))

random.seed(SEED)
with db.db() as c:
    ids = [r[0] for r in c.execute(
        "select id from resources where subject like '%数学%' and parse_status='parsed' "
        "and question_count between 10 and 60 and path like '%.pdf' order by random() limit "
        + str(N + len(done))).fetchall()]
ids = [x for x in ids if x not in done][:N]
print('本轮 %d 卷' % len(ids))

new = not os.path.exists(OUT)
f = open(OUT, 'a', newline='', encoding='utf-8-sig')
w = csv.writer(f)
if new:
    w.writerow(['rid', 'name', '库题数', '新题数', '库串题', '新串题', '库尾节', '新尾节',
                '库均长', '新均长', '新短残', '用时'])

for k, rid in enumerate(ids, 1):
    with db.db() as c:
        r = dict(c.execute('select id,path,name,subject,grade,stage from resources where id=?', [rid]).fetchone())
        qsdb = c.execute('select stem from questions where resource_id=?', [rid]).fetchall()
    old = metrics([dict(stem=x[0]) for x in qsdb])
    os.environ['PARSE_QEDGE'] = '1'
    os.environ['PARSE_SECT'] = '1'
    t0 = time.time()
    try:
        qs = parser.parse_resource(r)[1]
    except Exception as e:
        print('rid=%s 解析异常 %s' % (rid, e)); continue
    dt = time.time() - t0
    nm = metrics(qs)
    w.writerow([rid, (r.get('name') or '')[:40], old[0], nm[0], old[1], nm[1], old[2], nm[2],
                old[3], nm[3], nm[4], round(dt, 1)])
    f.flush()
    if k % 10 == 0:
        print('  %d/%d rid=%s 库%d→新%d 串%d→%d 尾节%d→%d %.0fs' % (k, len(ids), rid, old[0], nm[0], old[1], nm[1], old[2], nm[2], dt))
f.close()
print('完成', OUT)
