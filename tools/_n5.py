import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
for i in (1959155,1959156,1959157,1959159):
    r=cur.execute("select id,seq,answer,analysis,pickable,cond_reason,options from questions where id=?",(i,)).fetchone()
    print(r[0],'seq',r[1],'| ans=',repr(r[2])[:120],'| ana=',repr(r[3])[:200],'| pick',r[4],'|',r[5],'| opt',repr(r[6])[:80])
