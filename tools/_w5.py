import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
for i in (801995,802064,679738,758963):
    print(i, cur.execute('select qtype,has_answer,answer,options,cond_bad from questions where id=?',(i,)).fetchone()[:4])
