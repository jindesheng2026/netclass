import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
s,a,ana=cur.execute("select stem,answer,analysis from questions where id=1840917").fetchone()
print(repr(s))
print('---解析 repr 前 300')
print(repr(ana[:300]))
