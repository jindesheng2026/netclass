# -*- coding: utf-8 -*-
"""step3: 执行删除 + 同步 resources.question_count"""
import sqlite3, time

DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
con.isolation_level = None

before = con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
tgt = con.execute("SELECT COUNT(*) FROM _del_nonstem").fetchone()[0]
print("删前 %d 题，目标 %d 题" % (before, tgt))

t = time.time()
con.execute("BEGIN IMMEDIATE")
con.execute("DELETE FROM questions WHERE id IN (SELECT id FROM _del_nonstem)")
print("delete 完成 %.1fs" % (time.time() - t))

t = time.time()
con.execute("""
UPDATE resources SET question_count = (
  SELECT COUNT(*) FROM questions q WHERE q.resource_id = resources.id
)""")
print("question_count 同步完成 %.1fs" % (time.time() - t))
con.execute("COMMIT")

after = con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
print("删后 %d 题（减少 %d）" % (after, before - after))

# 校验：删空了的卷
empty = con.execute("SELECT COUNT(*) FROM resources WHERE question_count=0").fetchone()[0]
print("现在 question_count=0 的卷：%d" % empty)

print("\n--- 剩余按学科")
for r in con.execute("""
select coalesce(nullif(trim(r.subject),''),'(未标科目)') sj, count(*) n, sum(q.pickable) pk
from questions q join resources r on r.id=q.resource_id group by sj order by n desc"""):
    print("   %-10s 题 %7d  可组卷 %7d" % (r[0], r[1], r[2] or 0))

print("\n--- 非数理化剩余不可组卷（应为 0 或极少）")
n = con.execute("""
select count(*) from questions q join resources r on r.id=q.resource_id
where coalesce(r.subject,'') in ('语文','英语','道法','生物','历史','地理','科学','')
  and not (q.pickable=1 and coalesce(trim(r.stage),'') in ('小学','初中')
           and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1))""").fetchone()[0]
print("   %d 题" % n)
con.close()
