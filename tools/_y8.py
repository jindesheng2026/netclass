import sqlite3, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
for r in cur.execute('select id,seq,stem from questions where resource_id=17987 order by seq limit 12'):
    print(r[1],r[0],'|',re.sub(r'\s+',' ',(r[2] or ''))[:80])
