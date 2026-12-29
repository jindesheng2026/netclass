import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("卷总数:", c.execute("select count(*) from resources").fetchone()[0])
print("最大卷id:", c.execute("select max(id) from resources").fetchone()[0])
print("池内卷数:", c.execute("select count(distinct resource_id) from questions where pickable=1").fetchone()[0])
print("--- 最近 8 卷 ---")
for r in c.execute("select id,substr(name,1,38),parse_status,question_count,quality,subject,grade from resources order by id desc limit 8"):
    print(r)
print("--- 解析状态分布 ---")
for r in c.execute("select parse_status,count(*) from resources group by 1 order by 2 desc"):
    print(r)
