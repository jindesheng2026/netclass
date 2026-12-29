import sqlite3, csv
rows=[r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\连续运算符_20261205.csv",encoding="utf-8-sig"))
      if "|" not in r["题干"]]
print("拟出池",len(rows),"题")
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
n=0
for r in rows:
    n+=c.execute("update questions set pickable=0 where id=? and pickable=1",(int(r["题id"]),)).rowcount
c.commit()
print("实际出池",n)
print("池内",c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("有效可出卷",c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
print("1943519 pickable=",c.execute("select pickable from questions where id=1943519").fetchone()[0])
c.close()
