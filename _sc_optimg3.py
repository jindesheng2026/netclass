# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import db
from collections import Counter

IMG = re.compile(u'\u3010IMG:([^\u3011\s]*)\u3011')
LAB = [u'A\uff0e', u'B\uff0e', u'C\uff0e' + chr(0), u'D\uff0e']
LAB = [u'A\uff0e', u'B\uff0e', u'C\uff0e', u'D\uff0e']

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids = [int(r[0]) for r in c.execute(
        "select q.id from questions q join resources r on r.id=q.resource_id "
        "where q.pickable=1 and q.stem like '%\u3010IMG:%' "
        "and q.stem like '%A\uff0e%' and q.stem like '%D\uff0e%' "
        "and q.answer in ('A','B','C','D')").fetchall()]
    rows = []
    for qid in ids:
        r = c.execute("select id,stem,answer,resource_id,seq from questions where id=?", [qid]).fetchone()
        s = r[1]
        ps = [s.find(l) for l in LAB]
        if min(ps) < 0 or not (ps[0] < ps[1] < ps[2] < ps[3]):
            continue
        segs = [s[ps[0]+2:ps[1]], s[ps[1]+2:ps[2]], s[ps[2]+2:ps[3]], s[ps[3]+2:]]
        # 严格：选项段去掉图标记和空白后完全为空
        strict = all(IMG.sub('', x).strip() == '' and IMG.search(x) is None for x in segs)
        if not strict:
            continue
        rows.append((qid, r[3], r[4], r[2], len(IMG.findall(s)), s))

print('严格全空命中', len(rows))
print('图数分布:', Counter(x[4] for x in rows))
print()
print('图数!=4:')
for x in rows:
    if x[4] != 4:
        print('  #%d rid%d seq%d 答案%s 图%d  尾:%s' % (x[0], x[1], x[2], x[3], x[4], x[5][-70:].replace(chr(10), '~')))
print()
print('图数==4 的题号:', ' '.join(str(x[0]) for x in rows if x[4] == 4))
import csv
with open(r'E:\jin\netclass\data\export\选项图堆题干_候选_20261214.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['题号', '卷ID', '题序', '答案', '图数', '题干'])
    for x in rows:
        w.writerow(x)
print('台账写出', len(rows))
