import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q="""select count(*) from questions q where q.pickable=1 and q.resource_id not in
     (select rid from pool_block where coalesce(active,1)=1)"""
print("池内可出卷题:", c.execute(q).fetchone()[0])
print("池内带答案:", c.execute(q.replace("count(*)","count(*)")+" and q.has_answer=1").fetchone()[0])
