# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
print("--- 表清单")
for r in con.execute("select name from sqlite_master where type='table' order by name"):
    print("   ", r[0])
print("\n--- 引用 resource_id / rid 的表")
for r in con.execute("select name from sqlite_master where type='table'"):
    t = r[0]
    if t.startswith("sqlite_"): continue
    cols = [c[1] for c in con.execute("PRAGMA table_info(%s)" % t)]
    hits = [c for c in cols if c in ("resource_id","rid")]
    if hits: print("   %-20s %s  行数 %d" % (t, hits, con.execute("select count(*) from %s" % t).fetchone()[0]))

print("\n--- 空卷核对")
q = "select id from resources where coalesce(question_count,0)=0"
print("question_count=0 的卷:", con.execute("select count(*) from resources where coalesce(question_count,0)=0").fetchone()[0])
print("其中实际仍有题的:", con.execute("select count(*) from resources r where coalesce(r.question_count,0)=0 and exists(select 1 from questions q where q.resource_id=r.id)").fetchone()[0])
print("总 resources:", con.execute("select count(*) from resources").fetchone()[0])

print("\n--- 空卷按学科/分类")
for r in con.execute("""
select coalesce(nullif(trim(subject),''),'(空)') sj, coalesce(nullif(trim(category),''),'(空)') cat, count(*) n
from resources where coalesce(question_count,0)=0 group by sj, cat order by n desc limit 20"""):
    print("   %-10s %-10s %6d" % (r[0], r[1], r[2]))
con.close()
