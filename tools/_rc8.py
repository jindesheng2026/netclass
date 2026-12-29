import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
for r in c.execute("select id,resource_id,analysis from questions where pickable=1 and (analysis like '%（解析版）%' or analysis like '%（学生版）%')"):
    print("#%d 卷%d %r"%(r[0],r[1],r[2][-120:]))
