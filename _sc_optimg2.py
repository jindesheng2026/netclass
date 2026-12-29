# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db
from collections import Counter

IMG = re.compile(u'\u3010IMG:([^\u3011\s]+)\u3011')
LAB = [u'A\uff0e', u'B\uff0e', u'C\uff0e', u'D\uff0e']

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids = [int(r[0]) for r in c.execute(
        "select q.id from questions q join resources r on r.id=q.resource_id "
        "where q.pickable=1 and q.stem like '%\u3010IMG:%' "
        "and q.stem like '%A\uff0e%' and q.stem like '%D\uff0e%' "
        "and q.answer in ('A','B','C','D')").fetchall()]
    print('候选', len(ids))
    rows = []
    for qid in ids:
        r = c.execute("select id,stem,answer from questions where id=?", [qid]).fetchone()
        s = r[1]
        ps = [s.find(l) for l in LAB]
        if min(ps) < 0 or not (ps[0] < ps[1] < ps[2] < ps[3]):
            continue
        segs = [s[ps[0]+2:ps[1]], s[ps[1]+2:ps[2]], s[ps[2]+2:ps[3]], s[ps[3]+2:]]
        empty = sum(1 for x in segs if len(IMG.sub('', x).strip()) < 3 and IMG.search(x) is None)
        if empty != 4:
            continue
        tot = len(IMG.findall(s))
        rows.append((qid, r[2], tot, s))

print('全空标签命中', len(rows))
print('图数分布:', Counter(x[2] for x in rows))
print()
for qid, ans, tot, s in rows:
    if tot != 4:
        print('#%d 答案%s 图%d  尾:%s' % (qid, ans, tot, s[-100:].replace(chr(10), '~')))
print()
print('=== 图数==4 ===')
for qid, ans, tot, s in rows:
    if tot == 4:
        print('#%d 答案%s  尾:%s' % (qid, ans, s[-100:].replace(chr(10), '~')))
