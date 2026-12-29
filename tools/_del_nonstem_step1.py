# -*- coding: utf-8 -*-
"""step1: 固化待删集合 _del_nonstem(181,930 题)，只建表不删

口径与 tools/_nonstem_final.py 的「不可组卷」完全一致：
  非 OK = NOT (pickable=1 AND 学段∈小学初中 AND 不在 pool_block)
  且 subject ∈ 语文/英语/道法/生物/历史/地理/科学/空
"""
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
NON = "('语文','英语','道法','生物','历史','地理','科学','')"

con = sqlite3.connect(DB)
con.execute("DROP TABLE IF EXISTS _del_nonstem")
con.execute("CREATE TABLE _del_nonstem (id INTEGER PRIMARY KEY, resource_id INTEGER)")

OK = """(
  q.pickable=1
  AND coalesce(trim(r.stage),'') in ('小学','初中')
  AND NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND coalesce(pb.active,1)=1)
)"""

con.execute("""
INSERT INTO _del_nonstem(id, resource_id)
SELECT q.id, q.resource_id
FROM questions q JOIN resources r ON r.id=q.resource_id
WHERE coalesce(r.subject,'') in %s AND NOT %s
""" % (NON, OK))
con.commit()

n = con.execute("SELECT COUNT(*) FROM _del_nonstem").fetchone()[0]
vol = con.execute("SELECT COUNT(DISTINCT resource_id) FROM _del_nonstem").fetchone()[0]
tot = con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
print("待删集合 %d 题 / %d 卷" % (n, vol))
print("全库 %d 题，删后剩 %d 题" % (tot, tot - n))

print("\n--- 按学科")
for r in con.execute("""
select coalesce(nullif(trim(r.subject),''),'(未标科目)') sj, count(*) n
from _del_nonstem d join resources r on r.id=d.resource_id
group by sj order by n desc"""):
    print("   %-10s %7d" % (r[0], r[1]))

print("\n--- 按资源分类（category）")
for r in con.execute("""
select coalesce(nullif(trim(r.category),''),'(空)') c, count(*) n, count(distinct r.id) v
from _del_nonstem d join resources r on r.id=d.resource_id
group by c order by n desc limit 12"""):
    print("   %-14s 题 %7d  卷 %d" % (r[0], r[1], r[2]))

print("\n--- 按学段")
for r in con.execute("""
select coalesce(nullif(trim(r.stage),''),'(空)') s, count(*) n
from _del_nonstem d join resources r on r.id=d.resource_id
group by s order by n desc"""):
    print("   %-8s %7d" % (r[0], r[1]))

# 其中有多少是「正本」—— 即卷 dup_of 为空（删了就真没了）
n_primary = con.execute("""
select count(*) from _del_nonstem d join resources r on r.id=d.resource_id
where coalesce(trim(r.dup_of),'')=''""").fetchone()[0]
n_high = con.execute("""
select count(*) from _del_nonstem d join resources r on r.id=d.resource_id
where coalesce(trim(r.stage),'') not in ('小学','初中')""").fetchone()[0]
print("\n其中：卷非重复（正本）%d 题；学段非小学初中（高中等）%d 题" % (n_primary, n_high))
con.close()
