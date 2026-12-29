# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
E = "coalesce(question_count,0)=0"
print("exams 属于空卷:", con.execute("select count(*) from exams where resource_id in (select id from resources where %s)" % E).fetchone()[0])
print("copyright_tier 属于空卷:", con.execute("select count(*) from copyright_tier where resource_id in (select id from resources where %s)" % E).fetchone()[0])
print("pool_block 属于空卷:", con.execute("select count(*) from pool_block where rid in (select id from resources where %s)" % E).fetchone()[0])
print("parse_jobs 属于空卷:", con.execute("select count(*) from parse_jobs where resource_id in (select id from resources where %s)" % E).fetchone()[0])
print("\n空卷里原题数本就不为 0 的（本次被删空的）:")
for r in con.execute("""
select coalesce(nullif(trim(r.subject),''),'(空)') sj, count(*) n
from resources r where coalesce(r.question_count,0)=0
 and exists(select 1 from _del_nonstem d where d.resource_id=r.id) group by sj order by n desc"""):
    print("   %-8s %6d 卷" % (r[0], r[1]))
print("\nexam 记录:")
for r in con.execute("select id, resource_id, coalesce(title,'') from exams limit 10"):
    print("   ", r)
con.close()
