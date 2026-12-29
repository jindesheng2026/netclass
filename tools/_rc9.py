import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
cur=c.execute("update questions set pickable=0 where pickable=1 and (analysis like '%（解析版）%' or analysis like '%（学生版）%')")
print("出池:",cur.rowcount)
c.commit()
q=lambda s: c.execute(s).fetchone()[0]
print("残留 stem/ana 页眉:", q("select count(*) from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%' or analysis like '%（解析版）%' or analysis like '%（学生版）%')"))
print("池内:", q("select count(*) from questions where pickable=1"))
print("可出卷:", q("select count(*) from questions where pickable=1 and has_answer=1"))
