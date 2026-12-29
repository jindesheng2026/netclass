# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
q = lambda s: con.execute(s).fetchone()[0]
print("questions %d ｜ resources %d" % (q("select count(*) from questions"), q("select count(*) from resources")))
print("pickable=1 %d ｜ opts_bad=1 %d ｜ 有答案 %d" % (q("select count(*) from questions where pickable=1"),
      q("select count(*) from questions where coalesce(opts_bad,0)=1"), q("select count(*) from questions where has_answer=1")))
print("question_fp %d 行 / %d 组 ｜ 孤儿 %d" % (q("select count(*) from question_fp"), q("select count(distinct fp) from question_fp"),
      q("select count(*) from question_fp where qid not in (select id from questions)")))
print("空卷 %d ｜ 孤儿题 %d" % (q("select count(*) from resources where question_count=0"), q("select count(*) from questions where resource_id not in (select id from resources)")))
print("\n学科分布：")
for r in con.execute("""select r.subject s, count(*) c, sum(q.pickable) p from questions q join resources r on r.id=q.resource_id
  group by 1 order by 2 desc"""):
    print("  %-4s %7d ｜ 可组卷 %7d" % (r['s'], r['c'], r['p'] or 0))
print("\n数学：")
n = q("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='数学'")
a = q("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.has_answer=1")
p = q("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=1")
pa = q("select count(*) from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=1 and q.has_answer=1")
print("  共 %d ｜ 有答案 %d (%.1f%%) ｜ 可组卷 %d ｜ 可组卷且有答案 %d" % (n, a, 100.0*a/n, p, pa))
con.close()
