# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
tot = con.execute("select count(*) from questions").fetchone()[0]
p1 = con.execute("select count(*) from questions where pickable=1").fetchone()[0]
print("全库 %d ｜ pickable=1 %d (%.1f%%)" % (tot, p1, 100.0*p1/tot))
print("\n学科  题数    可组卷   占比")
for r in con.execute("""select r.subject s, count(*) n, sum(q.pickable) p from questions q join resources r on r.id=q.resource_id
  group by r.subject order by n desc"""):
    print("%-4s %7d %7d %6.1f%%" % (r['s'] or '未标', r['n'], r['p'] or 0, 100.0*(r['p'] or 0)/r['n']))
print("\n数学按学段：")
for r in con.execute("""select coalesce(r.stage,'空') s, count(*) n, sum(q.pickable) p from questions q join resources r on r.id=q.resource_id
  where r.subject='数学' group by s order by n desc"""):
    print("  %-3s %7d %7d %6.1f%%" % (r['s'], r['n'], r['p'] or 0, 100.0*(r['p'] or 0)/r['n']))
# 新规则出池的须知题剩余
n = con.execute("select count(*) from questions where pickable=1 and length(stem)<320 and instr(substr(stem,1,80),'答卷前')>0").fetchone()[0]
print("\n池内仍含「答卷前」：", n)
con.close()
