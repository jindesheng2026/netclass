import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("=== stem 残留 ===")
for r in c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%') limit 3"):
    print("#%d 卷%d"%(r[0],r[1])); print(repr(r[2][-200:])); print()
print("=== ana 残留 ===")
for r in c.execute("select id,resource_id,analysis from questions where pickable=1 and (analysis like '%（解析版）%' or analysis like '%（学生版）%') limit 3"):
    print("#%d 卷%d"%(r[0],r[1])); print(repr(r[2][-200:])); print()
