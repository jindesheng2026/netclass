# -*- coding: utf-8 -*-
"""题干吞并下一题：短题干（≤4 行）+ 尾部出现带出处/题面词的题号行 → 视为串题。"""
import sys, re, collections, random, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
R_QNO = re.compile(u'^\\s*(\\d{1,4})\\s*[.．、]\\s*(?!\\d)(\\S.*)$')
R_OPT = re.compile(u'^[A-DＡ-Ｄ][．.、]')
R_SRC = re.compile(u'[（(]\\s*(19|20)\\d\\d')
R_START = re.compile(u'(如图|下列|已知|若|计算|求|判断|选择|填空|解答|化简|阅读|观察)')
def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

rows = []
pk = collections.Counter()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur = c.execute('select id,resource_id,seq,pickable,stem from questions')
    while True:
        b = cur.fetchmany(2000)
        if not b:
            break
        for q in b:
            s = q[4] or ''
            lines = s.split('\n')
            ne = [x.strip() for x in lines if x.strip()]
            if len(ne) < 2 or len(ne) > 4:
                continue
            idx = None
            for i, ln in enumerate(lines):
                t = ln.strip()
                if not t or R_OPT.match(t):
                    continue
                m = R_QNO.match(t)
                if not m:
                    continue
                body = m.group(2)
                if len(body) < 18 or len(t) > 90:
                    continue
                if not (R_SRC.search(body) or R_START.match(body)):
                    continue
                if u'：' in body[:6] or u':' in body[:6]:
                    continue
                idx = i
            if idx is None:
                continue
            pos = sum(1 for x in lines[:idx] if x.strip())
            if pos >= len(ne) - 1:
                continue
            head = '\n'.join(lines[:idx]).strip()
            if len(head) < 8:
                continue
            pk[q[3]] += 1
            rows.append([q[1], q[0], q[2], q[3], len(ne), pos, clean(head), clean(s)])

print('命中', len(rows), 'pool', pk.most_common())
p = r'E:\jin\netclass\data\export\题干吞并下一题_清单_20261213.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'qid', 'seq', 'pickable', '总行', '题号行位置', '前半段', '原题干'])
    w.writerows(rows)
print('->', p)
random.seed(81)
for r in random.sample(rows, min(14, len(rows))):
    print('\nrid=%s seq=%s pk=%s 行%d/%d' % (r[0], r[2], r[3], r[5], r[4]))
    print('  全:', r[7].replace('\n', ' / ')[:200])

if APPLY:
    import datetime
    ts = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    with db.db() as c:
        c.execute('CREATE TABLE IF NOT EXISTS _nextq_bak(qid INTEGER, rid INTEGER, stem TEXT, pickable INTEGER, txt_bad TEXT, act TEXT, ts TEXT)')
        c.execute('DELETE FROM _nextq_bak')
        n_cut = n_out = 0
        for r in rows:
            old = c.execute('select stem,pickable,txt_bad from questions where id=?', (r[1],)).fetchone()
            c.execute('insert into _nextq_bak(qid,rid,stem,pickable,txt_bad,act,ts) values(?,?,?,?,?,?,?)',
                      (r[1], r[0], old[0] if old else None, old[1] if old else None, old[2] if old else None,
                       'cut' if len(r[6]) >= 12 else 'out', ts))
            if len(r[6]) >= 12:
                cur2 = c.execute('update questions set stem=? where id=?', (r[6], r[1]))
                n_cut += cur2.rowcount
            else:
                cur2 = c.execute("update questions set pickable=0, txt_bad='题干吞并下一题(残)' where id=?", (r[1],))
                n_out += cur2.rowcount
            if (n_cut + n_out) % 200 == 0:
                c.commit()
        c.commit()
        print('备份', c.execute('select count(*) from _nextq_bak').fetchone()[0], '截断', n_cut, '出池', n_out,
              'pickable', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
