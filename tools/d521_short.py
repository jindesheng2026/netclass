# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for i in [2237754,2238180,2238805,2239474]:
    r=con.execute("SELECT id,resource_id,stem,answer,options,analysis FROM questions WHERE id=?",(i,)).fetchone()
    if r:
        print(" #%d rid=%s 答:%s"%(r["id"],r["resource_id"],r["answer"]))
        print("   stem:",(r["stem"] or "")[:80])
        print("   opts:",(r["options"] or "")[:80])
        print("   ana:",(r["analysis"] or "")[:60])
con.close()
