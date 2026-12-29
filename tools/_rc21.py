import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
r=c.execute("select id,pickable,stem from questions where id=1894178").fetchone()
print("#1894178 pickable=",r[1])
r=c.execute("select id,pickable,substr(stem,-50) from questions where id=1842107").fetchone()
print("#1842107 pickable=%s 尾=%r"%(r[1],r[2]))
r=c.execute("select id,pickable,substr(stem,-40) from questions where id=1894163").fetchone()
print("#1894163 pickable=%s"%r[1])
q=lambda s:c.execute(s).fetchone()[0]
print("池内:", q("select count(*) from questions where pickable=1"))
print("可出卷:", q("select count(*) from questions where pickable=1 and has_answer=1"))
print("残留 页\\n章节:", q("select count(*) from questions where pickable=1 and stem like '%'||char(10)||'页'||char(10)||'%'"))
print("残留 证明过程缺失:", q("select count(*) from questions where pickable=1 and stem like '%证明过程缺失%'"))
