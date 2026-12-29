import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
pats=["（解析版）","（学生版）","（原卷版）","（教师版）","(解析版)","(学生版)"]
for p in pats:
    n=c.execute("select count(*) from questions where analysis like ? and pickable=1",('%'+p+'%',)).fetchone()[0]
    if n: print("analysis 含%s：%d"%(p,n))
print("--- 样例 ---")
for r in c.execute("select id,resource_id,substr(analysis,-120) t from questions where pickable=1 and (analysis like '%（解析版）%' or analysis like '%（学生版）%') limit 5"):
    print("#%d 卷%d 尾部=%r"%(r[0],r[1],r[2]))
print("--- stem 含版本标签 ---")
n=c.execute("select count(*) from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%')").fetchone()[0]
print(n)
