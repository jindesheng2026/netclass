# -*- coding: utf-8 -*-
import sqlite3, os, sys
DB=os.path.join(r"E:\jin\netclass","data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
n=con.execute("""SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.active=1 AND q.pickable=0""").fetchone()["c"]
print("出池残留 active 标",n)
if ap=="--apply":
    con.execute("""UPDATE quality_flags SET active=0 WHERE active=1 AND qid IN
    (SELECT id FROM questions WHERE pickable=0)""")
    con.commit()
    left=con.execute("""SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid
    WHERE f.active=1 AND q.pickable=0""").fetchone()["c"]
    print("清理后剩余",left)
con.close()
