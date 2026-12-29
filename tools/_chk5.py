import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("池内可出卷题:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("带答案:", c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
print("闸内卷:", c.execute("select count(*) from pool_block where coalesce(active,1)=1").fetchone()[0])
print("opts_bad:", c.execute("select count(*) from questions where opts_bad=1").fetchone()[0])
print("总题:", c.execute("select count(*) from questions").fetchone()[0])
