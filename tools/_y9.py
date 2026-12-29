import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
print('池', cur.execute('select count(*),sum(has_answer) from questions where pickable=1').fetchone())
