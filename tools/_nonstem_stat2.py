# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NONSTEM = "('语文','英语','道法','生物','历史','地理','科学','')"
def q(sql, args=()):
    return c.execute(sql, args).fetchall()

print("--- cond_bad 取值分布（非数理化）")
for r in q("""select q.cond_bad, count(*) from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s group by q.cond_bad order by 2 desc""" % NONSTEM):
    print("   cond_bad=%r  %d" % (r[0], r[1]))

print("\n--- pickable 取值分布（非数理化）")
for r in q("""select q.pickable, count(*) from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s group by q.pickable order by 2 desc""" % NONSTEM):
    print("   pickable=%r  %d" % (r[0], r[1]))

print("\n--- 不可组卷题按卷屏蔽等级拆分（非数理化）")
for r in q("""select coalesce(pb.level,'(未屏蔽)') lv, count(*) n, count(distinct q.resource_id) vol
from questions q join resources r on r.id=q.resource_id
left join pool_block pb on pb.rid=q.resource_id and pb.active=1
where coalesce(r.subject,'') in %s and q.pickable=0 group by lv order by n desc""" % NONSTEM):
    print("   level=%-8s 题 %6d  卷 %d" % (r[0], r[1], r[2]))

print("\n--- cond_bad=1 的原因分布（非数理化，前 25）")
for r in q("""select coalesce(q.cond_reason,'(空)') cr, count(*) n
from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in %s and q.cond_bad=1 group by cr order by n desc limit 25""" % NONSTEM):
    print("   %-46s %d" % (r[0][:46], r[1]))
c.close()
