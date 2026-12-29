import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("=== 残留三、解答题 样例 ===")
for r in c.execute("select id,resource_id,substr(analysis,instr(analysis,'三、解答题')-40,140) from questions where pickable=1 and analysis like '%三、解答题%' limit 5"):
    print("#%d 卷%d %r"%(r[0],r[1],r[2]))
print()
print("=== 残留本题共 样例 ===")
for r in c.execute("select id,resource_id,substr(analysis,instr(analysis,'本题共')-40,140) from questions where pickable=1 and analysis like '%本题共%小题%' limit 5"):
    print("#%d 卷%d %r"%(r[0],r[1],r[2]))
