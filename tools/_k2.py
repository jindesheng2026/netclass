import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=180);c.text_factory=str
n=c.execute("select count(*) from questions where kp is not null and kp<>''").fetchone()[0]
print("已有kp题数",n)
for r in c.execute("select kp,count(*) c from questions where kp is not null and kp<>'' group by kp order by c desc limit 15"):
    print("  ",r[0],"|",r[1])
print("--- 列结构")
for r in c.execute("pragma table_info(questions)"):
    print("  ",r[1],r[2])
