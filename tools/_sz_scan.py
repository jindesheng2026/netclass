# -*- coding: utf-8 -*-
import sqlite3, re, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id, resource_id, coalesce(stem,''), coalesce(answer,''), coalesce(analysis,'') from questions where stem like '%深圳初中生%' or answer like '%深圳初中生%' or analysis like '%深圳初中生%'").fetchall()
print("含深圳初中生 %d 题" % len(rows))
vol = collections.Counter(r[1] for r in rows)
print("涉及卷数", len(vol), "TOP", vol.most_common(8))
# 抽取每个出现位置的上下文形态
ctxs = []
for qid, rid, s, a, an in rows[:60]:
    t = s + '|' + a + '|' + an
    for m in re.finditer('深圳初中生', t):
        ctxs.append(t[max(0,m.start()-30):m.end()+30].replace('\n',' '))
print("\n样例 %d:" % len(ctxs))
for x in ctxs[:22]:
    print("  ", repr(x))
c.close()
