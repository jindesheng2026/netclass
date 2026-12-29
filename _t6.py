import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("PRAGMA busy_timeout=900000")
for rid in (731663,737469):
    r=c.execute("select id,name,path,ext,stage,grade,subject,parse_status,question_count,answer_count,internal_only,dup_of from resources where id=?",(rid,)).fetchone()
    print("="*78)
    print("RID", rid, tuple(r) if r else None)
    qs=c.execute("select id,seq,qtype,substr(stem,1,60),answer,pickable,has_answer from questions where resource_id=? order by seq",(rid,)).fetchall()
    print("题数", len(qs))
    for q in qs: print(tuple(q))
