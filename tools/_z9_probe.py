# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
print("--- Z9 分布：按学科")
rows = c.execute("""
select r.subject, count(*) n from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(trim(r.dup_of),'')=''
  and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
  and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
  and coalesce(q.cond_bad,0)=0 and coalesce(q.opts_bad,0)=0
  and length(trim(q.stem))>=8
group by r.subject order by n desc""" % NON).fetchall()
for r in rows:
    print("   %-8s %d" % (r[0], r[1]))

print("\n--- 英语 Z9 样例题干")
for r in c.execute("""
select q.id, q.qtype, q.has_answer, substr(q.stem,1,110) from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'')='英语' and q.pickable=0
  and coalesce(trim(r.dup_of),'')='' and coalesce(r.internal_only,0)=0
  and coalesce(r.category,'')<>'教辅' and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)
  and coalesce(q.cond_bad,0)=0 and coalesce(q.opts_bad,0)=0
  and length(trim(q.stem))>=8
limit 10"""):
    print("\n   #%s %s has_ans=%s" % (r[0], r[1], r[2]))
    print("      ", repr(r[3]))
c.close()
