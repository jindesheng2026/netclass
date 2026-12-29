# -*- coding: utf-8 -*-
"""切块边界（D255）dry 对比：同一卷 PARSE_QEDGE=1 / =0 两遍解析，看题数与串题。"""
import sys, os, re, time
sys.path.insert(0, r'E:\jin\netclass')
import db, parser

ARG = sys.argv[1] if len(sys.argv) > 1 else '739485,737710,740954,736050,732506,737713,731751,732708,737901,738344'
if ARG.isdigit():
    n = int(ARG)
    with db.db() as c:
        RIDS = [r[0] for r in c.execute(
            "select id from resources where subject like '%数学%' and parse_status='parsed' "
            "and question_count between 15 and 30 order by random() limit " + str(n)).fetchall()]
    print('随机卷 %d 个: %s' % (n, ','.join(str(x) for x in RIDS)))
else:
    RIDS = [int(x) for x in ARG.split(',')]
QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')
def is_mix(s):
    ne = [x.strip() for x in (s or '').split('\n') if x.strip()]
    if len(ne) < 2:
        return False
    for ln in ne[1:]:
        m = QNO.match(ln)
        if not m:
            continue
        body = m.group(2)
        if len(body) < 18 or len(ln) > 90:
            continue
        if u'：' in body[:6] or u':' in body[:6]:
            continue
        if SRC.search(body) or START.match(body):
            return True
    return False

with db.db() as c:
    rs = {r['id']: dict(r) for r in c.execute(
        'select id,path,name,subject,grade,stage from resources where id in (%s)' % ','.join('?' * len(RIDS)),
        RIDS).fetchall()}

for rid in RIDS:
    r = rs.get(rid)
    if not r:
        print('rid=%s 不存在' % rid); continue
    out = {}
    for flag in ('1', '0'):
        os.environ['PARSE_QEDGE'] = flag
        t0 = time.time()
        try:
            res = parser.parse_resource(r)
            qs = res[1]
        except Exception as e:
            print('rid=%s QEDGE=%s 解析异常 %s' % (rid, flag, e)); qs = []
        out[flag] = qs
    a, b = out['0'], out['1']
    hit_a = sum(1 for q in a if is_mix(q.get('stem')))
    hit_b = sum(1 for q in b if is_mix(q.get('stem')))
    print('\nrid=%s %s' % (rid, (r['name'] or '')[:40]))
    print('  旧 题%d 串题%d  平均stem%d' % (len(a), hit_a, sum(len(q.get('stem') or '') for q in a) // max(len(a), 1)))
    print('  新 题%d 串题%d  平均stem%d' % (len(b), hit_b, sum(len(q.get('stem') or '') for q in b) // max(len(b), 1)))
    if hit_b:
        for q in b:
            if is_mix(q.get('stem')):
                print('    仍串 seq=%s: %s' % (q.get('seq'), (q.get('stem') or '').replace('\n', ' / ')[:90]))
