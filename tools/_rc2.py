import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("=== 残留 stem 版本标签 ===")
for r in c.execute("select id,resource_id,stem from questions where pickable=1 and (stem like '%（解析版）%' or stem like '%（学生版）%') limit 4"):
    print("#%d 卷%d"%(r[0],r[1])); print(repr(r[2][:260])); print()
print("=== 残留 本题共N小题 ===")
for r in c.execute("select id,resource_id,stem from questions where pickable=1 and stem like '%本题共%小题%' limit 4"):
    print("#%d 卷%d"%(r[0],r[1])); print(repr(r[2][:260])); print()
