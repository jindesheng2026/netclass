import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s:c.execute(s).fetchone()[0]
print("analysis 含 本题共N小题:", q("select count(*) from questions where pickable=1 and analysis like '%本题共%小题%'"))
print("analysis 含 本大题共:", q("select count(*) from questions where pickable=1 and analysis like '%本大题共%'"))
print("analysis 含 共64分:", q("select count(*) from questions where pickable=1 and analysis like '%共%分%' and analysis like '%解答题%'"))
print("--- 卷738497 内 ---")
for r in c.execute("select id,seq,substr(analysis,-90) from questions where resource_id=738497 and (analysis like '%本题共%' or analysis like '%解答题%')"):
    print(" #%d seq=%s %r"%(r[0],r[1],r[2]))
print("--- 全库样例 ---")
for r in c.execute("select id,resource_id,substr(analysis,-120) from questions where pickable=1 and analysis like '%本题共%小题%' limit 4"):
    print(" #%d 卷%d %r"%(r[0],r[1],r[2]))
