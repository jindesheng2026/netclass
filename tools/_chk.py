import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
n1 = c.execute("select count(*) from questions where pickable=1 and length(trim(answer))<=4 and answer like '%.%'").fetchone()[0]
n2 = c.execute("select count(*) from questions where pickable=1 and answer glob '[A-Ha-h][.。、,，]*'").fetchone()[0]
print("score<=0 or >30 剩余:", c.execute("select count(*) from questions where pickable=1 and (score<=0 or score>30)").fetchone()[0])
print("like '%.%' 短答案:", n1)
print("glob 字母+标点:", n2)
for r in c.execute("select id,answer,qtype from questions where pickable=1 and answer glob '[A-Ha-h][.。、,，]*' limit 8"):
    print("  ", r[0], repr(r[1]), r[2])
