# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
t=con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
p=con.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
print("总",t,"在池",p,"池外",t-p)
for fl in ("bare_section_head","stem_head_trim"):
    r=con.execute("""SELECT COUNT(*) n, SUM(CASE WHEN q.pickable=1 THEN 1 ELSE 0 END) pp
      FROM quality_flags f JOIN questions q ON q.id=f.qid WHERE f.flag=? AND f.active=1""",(fl,)).fetchone()
    print(fl,"active",r["n"],"在池",r["pp"])
con.close()
