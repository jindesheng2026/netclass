import sqlite3, re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("PRAGMA busy_timeout=900000")
IMG=re.compile(r"【IMG:([^】]+)】")
rows=c.execute("select id,resource_id,seq,stem,options,answer,pickable from questions where options in ('[]','') and stem like '%【IMG:%' and pickable=1 limit 5").fetchall()
for r in rows:
    n=len(IMG.findall(r[3]))
    print("="*70)
    print(r[0], r[1], r[2], "图数", n, "答案", r[5])
    print(repr(r[3][:400]))
