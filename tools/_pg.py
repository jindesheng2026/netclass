import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows=list(c.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%'||char(10)||'页'||char(10)||'%' limit 25"))
print(len(rows))
for r in rows:
    s=r[2]; i=s.find("\n页\n")
    print("#%d 卷%d | %r"%(r[0],r[1],s[max(0,i-45):i+50]))
