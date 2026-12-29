import sqlite3, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
for r in cur.execute('select id,seq,qtype,stem,answer,pickable from questions where resource_id=737614 order by seq'):
    s=re.sub(r'\s+',' ',r[3] or '')
    print(r[1],r[0],r[2],'P%d'%r[5],'|',s[:88])
