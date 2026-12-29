import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("=== 残留 402 样例 ===")
for r in c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%') limit 3"):
    print("#%d 卷%d %r"%(r[0],r[1],r[2][:160])); print()
print("=== 故选 stem 样例 ===")
for r in c.execute("select id,resource_id,qtype,stem from questions where pickable=1 and stem like '%故选%' limit 3"):
    print("#%d 卷%d %s %r"%(r[0],r[1],r[2],r[3][:180])); print()
