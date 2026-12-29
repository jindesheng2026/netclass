import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s:c.execute(s).fetchone()[0]
print("残留 页独立行:", q("select count(*) from questions where pickable=1 and stem like '%'||char(10)||'页'||char(10)||'%'"))
print("池内:", q("select count(*) from questions where pickable=1"))
print("可出卷:", q("select count(*) from questions where pickable=1 and has_answer=1"))
r=c.execute("select pickable,substr(stem,-45) from questions where id=838503").fetchone()
print("#838503pick=%s 尾=%r"%(r[0],r[1]))
