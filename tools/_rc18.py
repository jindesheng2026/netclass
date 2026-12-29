import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("=== 残留 三、解答题 ===")
for r in c.execute("select id,resource_id,substr(analysis,instr(analysis,'三、解答题')-30,120) from questions where pickable=1 and analysis like '%三、解答题%' limit 4"):
    print("#%d 卷%d %r"%(r[0],r[1],r[2]))
