# -*- coding: utf-8 -*-
u"""剩余命中统计：在池还有多少、学科分布"""
import sqlite3, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
MARK = re.compile(u'【\\s*(解析|答案|详解|分析|点评|解答|考点|点睛)\\s*】|'
                  u'(?:^|\\n)\\s*(?:解析|解答|答案|详解|分析|点评)\\s*[：:]|'
                  u'(?:^|\\n)\\s*(?:解|答)\\s*[：:]')
rows = c.execute("SELECT q.id, q.pickable, q.stem, r.subject FROM questions q "
                 "LEFT JOIN resources r ON r.id=q.resource_id").fetchall()
n = p = 0
subj = collections.Counter()
pos0 = collections.Counter()
for qid, pick, stem, s in rows:
    st = stem or u''
    m = MARK.search(st)
    if not m:
        continue
    n += 1
    if pick:
        p += 1
        subj[s or u'?'] += 1
    pos0['开头(<=8字)' if m.start() <= 8 else '中段'] += 1
print(u'剩余命中 %d 题，其中仍在池 %d 题' % (n, p))
print(u'位置：%s' % dict(pos0))
print(u'在池学科分布：%s' % dict(subj.most_common(8)))
