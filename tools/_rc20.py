import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (1886898,1903986,1934959):
    r=c.execute("select id,resource_id,seq,pickable from questions where id=?",(qid,)).fetchone()
    print("#%d 卷%d seq=%s pickable=%s"%(r[0],r[1],r[2],r[3]))
q=lambda s:c.execute(s).fetchone()[0]
print("池内:", q("select count(*) from questions where pickable=1"))
print("可出卷:", q("select count(*) from questions where pickable=1 and has_answer=1"))
