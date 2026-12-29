import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
r=cur.execute("select id,opts_bad,cond_bad,cond_reason,pickable,options,answer,length(stem) from questions where resource_id=738486 and seq=4").fetchone()
print(r)
