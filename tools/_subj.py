# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("== resources.subject 分布 ==")
for s, n in c.execute("select subject, count(*) from resources group by 1 order by 2 desc limit 20"):
    print("  %-12s %s" % (s, n))
print("\n== 数理化卷（question_count>0）==")
for s in ("数学","物理","化学"):
    r = c.execute("select count(*), sum(question_count) from resources where subject=? and question_count>0", (s,)).fetchone()
    print("  %s 卷%s 题%s" % (s, r[0], r[1]))
print("\n== 池内数理化题 ==")
q = """select r.subject, count(*) from questions q join resources r on q.resource_id=r.id
       where q.pickable=1 and r.subject in ('数学','物理','化学') group by 1"""
for s, n in c.execute(q): print("  %-6s %s" % (s, n))
