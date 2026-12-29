import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s: c.execute(s).fetchone()[0]
print("残留 stem 含（解析版）:", q("select count(*) from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%')"))
print("残留 ana 含（解析版）:", q("select count(*) from questions where pickable=1 and analysis like '%（解析版）%'"))
print("池内 pickable=1:", q("select count(*) from questions where pickable=1"))
print("题干含本大题共:", q("select count(*) from questions where pickable=1 and stem like '%本大题共%'"))
print("题干含本题共*小题:", q("select count(*) from questions where pickable=1 and stem like '%本题共%小题%'"))
print("题干含选择题：", q("select count(*) from questions where pickable=1 and stem like '%选择题：%'"))
