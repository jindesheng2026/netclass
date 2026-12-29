import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
print('池', cur.execute('select count(*),sum(has_answer) from questions where pickable=1').fetchone())
print('737520 可挑', cur.execute('select count(*) from questions where resource_id=737520 and pickable=1').fetchone())
print('cond_bad', cur.execute('select count(*) from questions where cond_bad=1').fetchone())
