# -*- coding: utf-8 -*-
"""数学题专项分析 —— 第一层：结构"""
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
W = "from questions q join resources r on r.id=q.resource_id where r.subject='数学'"

tot, pk = con.execute("select count(*), sum(case when q.pickable=1 then 1 else 0 end) " + W).fetchone()
print("数学题 %d 道，pickable=1 %d 道（%.1f%%）" % (tot, pk, 100.0*pk/tot))
n卷, = con.execute("select count(distinct r.id) " + W).fetchone()
print("分布在 %d 个卷" % n卷)

COND = pick_rules.cond('q', 'r.subject')
real, = con.execute(
  """select count(*) from questions q join resources r on r.id=q.resource_id
     where r.subject='数学' and coalesce(trim(r.dup_of),'')='' and coalesce(r.internal_only,0)=0
       and coalesce(r.category,'')<>'教辅' and coalesce(trim(r.stage),'') in ('小学','初中')
       and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
       and (%s)""" % COND).fetchone()
print("按现行规则真可组卷：%d（%.1f%%）" % (real, 100.0*real/tot))

print("\n--- 题型分布")
for r in con.execute("select q.qtype, count(*) n, sum(case when q.pickable=1 then 1 else 0 end) p " + W + " group by q.qtype order by n desc"):
    print("   %-8s %8d  可组卷 %8d  %5.1f%%" % (r[0], r[1], r[2] or 0, 100.0*(r[2] or 0)/r[1]))

print("\n--- 学段分布")
for r in con.execute("select coalesce(nullif(trim(r.stage),''),'(空)') s, count(*) n, count(distinct r.id) v, sum(case when q.pickable=1 then 1 else 0 end) p " + W + " group by s order by n desc"):
    print("   %-6s %8d 题  %6d 卷  可组卷 %8d  %5.1f%%" % (r[0], r[1], r[2], r[3] or 0, 100.0*(r[3] or 0)/r[1]))

print("\n--- 年级分布")
for r in con.execute("select coalesce(nullif(trim(r.grade),''),'(空)') g, count(*) n, sum(case when q.pickable=1 then 1 else 0 end) p " + W + " group by g order by n desc limit 20"):
    print("   %-8s %8d  可组卷 %8d  %5.1f%%" % (r[0], r[1], r[2] or 0, 100.0*(r[2] or 0)/r[1]))

print("\n--- 卷分类")
for r in con.execute("select coalesce(nullif(trim(r.category),''),'(空)') c, count(*) n, count(distinct r.id) v, sum(case when q.pickable=1 then 1 else 0 end) p " + W + " group by c order by n desc"):
    print("   %-10s %8d 题  %6d 卷  可组卷 %8d  %5.1f%%" % (r[0], r[1], r[2], r[3] or 0, 100.0*(r[3] or 0)/r[1]))

print("\n--- 教材版本")
for r in con.execute("select coalesce(nullif(trim(r.edition),''),'(空)') e, count(*) n " + W + " group by e order by n desc limit 15"):
    print("   %-14s %8d" % (r[0], r[1]))
con.close()
