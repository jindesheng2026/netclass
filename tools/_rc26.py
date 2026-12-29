import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s:c.execute(s).fetchone()[0]
print("残留（N）²/³:", q("select count(*) from questions where pickable=1 and (stem like '%（1）²%' or stem like '%（2）³%' or stem like '%（1）³%' or stem like '%（3）²%')"))
print("池内:", q("select count(*) from questions where pickable=1"))
print("可出卷:", q("select count(*) from questions where pickable=1 and has_answer=1"))
r=c.execute("select options from questions where id=1287846").fetchone()
print("#1287846:", r[0])
