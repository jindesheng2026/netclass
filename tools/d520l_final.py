# -*- coding: utf-8 -*-
import sqlite3, os, collections
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
r=con.execute("""SELECT COUNT(*) n, SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) p,
  SUBSTR(f.detail,1,12) d FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='answer_relic_roll' AND f.active=1 GROUP BY d""").fetchall()
for x in r: print(x["d"],x["n"],"在池",x["p"])
t=con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
p=con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
print("总",t,"在池",p)
con.close()
