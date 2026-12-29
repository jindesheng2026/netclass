import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('池', cur.execute("select count(*),sum(has_answer) from questions where pickable=1").fetchone())
print('1942678', cur.execute("select pickable,cond_bad from questions where id=1942678").fetchone())
print('cond_bad 合计', cur.execute("select count(*) from questions where cond_bad=1").fetchone())
