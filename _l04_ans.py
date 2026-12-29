# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
for qid in (1721028, 1773964, 1268517):
    r = c.execute("select id,resource_id,seq,qtype,answer,length(stem),length(analysis) "
                  "from questions where id=?", (qid,)).fetchone()
    print(r)
print()
print('answer 长度分布抽样：')
for r in c.execute("select id,qtype,answer from questions where qtype='fill' limit 5"):
    print(r)
print('answer 为空/含图的填空题：')
print(c.execute("select count(*) from questions where qtype in ('fill','solve') and (answer is null or answer='')").fetchone())
