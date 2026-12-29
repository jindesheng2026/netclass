import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
for r in cur.execute("select kp,edition,term,chapter,chapter_title,vols,note from kp_dict where kp='勾股定理' order by vols desc"):
    print(r)
