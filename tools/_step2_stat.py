# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
tot = con.execute("select count(*) from questions").fetchone()[0]
p1 = con.execute("select count(*) from questions where pickable=1").fetchone()[0]
ha = con.execute("select count(*) from questions where has_answer=1").fetchone()[0]
print("\n全库 %d ｜ 可组卷 %d ｜ 有答案 %d" % (tot, p1, ha))
print("\n题型分布：")
for r in con.execute("select qtype, count(*) c, sum(pickable) p, sum(has_answer) a from questions group by qtype order by c desc"):
    print("  %-6s %7d 可组卷 %7d 有答案 %7d" % (r['qtype'], r['c'], r['p'] or 0, r['a'] or 0))
print("\n数学：")
r = con.execute("select count(*) n, sum(q.pickable) p from questions q join resources r on r.id=q.resource_id where r.subject='数学'").fetchone()
print("  %d 题 可组卷 %d (%.1f%%)" % (r['n'], r['p'], 100.0*r['p']/r['n']))
con.close()
