# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
COND = pick_rules.cond('q', 'r.subject')
base = """coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(trim(r.dup_of),'')=''
  and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
  and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)""" % NON
n1, = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s" % base).fetchone()
n2, = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and (%s)" % (base, COND)).fetchone()
print("pool_block/学段/重复/内部 都过关、但 pickable=0 的题：%d" % n1)
print("其中**按现行 pick_rules 判定应当可组卷**：%d 题（%.1f%%）" % (n2, 100.0*n2/n1))
print("即：库里的 pickable 与现行规则不一致，属于回填滞后")
print("\n--- 滞后题按学科")
for r in c.execute("select r.subject, count(*) n from questions q join resources r on r.id=q.resource_id where %s and (%s) group by r.subject order by n desc" % (base, COND)):
    print("   %-8s %d" % (r[0], r[1]))
c.close()
