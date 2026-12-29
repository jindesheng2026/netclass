# -*- coding: utf-8 -*-
import sqlite3, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
print("--- questions 列")
print([r[1] for r in c.execute("PRAGMA table_info(questions)")])
print("\n--- pool_block 列")
print([r[1] for r in c.execute("PRAGMA table_info(pool_block)")])
print("\n--- resources 列")
print([r[1] for r in c.execute("PRAGMA table_info(resources)")])
print("\n--- 按 subject 统计题量 / pickable")
rows = c.execute("""
select coalesce(r.subject,'(空)') sj,
       count(q.id) n,
       sum(case when q.pickable=1 then 1 else 0 end) ok,
       sum(case when q.cond_bad=1 then 1 else 0 end) cb,
       sum(case when q.pickable=0 and q.cond_bad<>1 then 1 else 0 end) other
from questions q join resources r on r.id=q.resource_id
group by sj order by n desc
""").fetchall()
for r in rows:
    print("  %-8s 总 %6d  可组卷 %6d  cond_bad %6d  其他不可 %6d" % (r['sj'], r['n'], r['ok'], r['cb'], r['other']))
print("\n--- pool_block 汇总")
for r in c.execute("select coalesce(level,'-') lv, count(distinct rid) vol, count(*) n from pool_block group by lv"):
    print("  level=%s 卷%d 记录%d" % (r[0], r[1], r[2]))
c.close()
