import sqlite3, json
ids=json.load(open(r'E:\jin\netclass\data\export\_r23_ids.json'))
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
n=0
for i in ids:
    cur.execute("update questions set cond_bad=1, cond_reason='R23 题干为定义/公式/知识梳理残片，不是题目' where id=?", (i,))
    n+=1
c.commit(); print('R23 出池', n)
