import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s: c.execute(s).fetchone()[0]
print("残留 stem 页眉:", q("select count(*) from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%' or stem like '%（原卷版）%' or stem like '%（教师版）%')"))
print("残留 ana 页眉:", q("select count(*) from questions where pickable=1 and (analysis like '%（解析版）%' or analysis like '%（学生版）%')"))
print("池内:", q("select count(*) from questions where pickable=1"))
