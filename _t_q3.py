import sqlite3
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=60); c.row_factory=sqlite3.Row
q=c.execute("select * from questions where id=1284611").fetchone()
r=c.execute("select id,name,subject,grade,path,question_count,answer_count,parse_status,quality from resources where id=?",(q["resource_id"],)).fetchone()
for k in q.keys():
    v=q[k]
    if v is None: continue
    s=str(v)
    if len(s)>700: s=s[:700]+"…"
    print(f"{k}: {s}")
print("flags:",[dict(f) for f in c.execute("select flag,detail,active from quality_flags where qid=?",(1284611,))])
print("res:",dict(r))
