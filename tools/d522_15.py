# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[1874971,1851360,1851717,2091051,2125094,2185406,2185540,2188405,2193469,2194763,2203135,2203395,2230724,2230918,2231012]
for i in ids:
    r=con.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE id=?",(i,)).fetchone()
    print("="*60)
    print("#%d [%s] S=%s"%(i,r["qtype"],(r["stem"] or "")[:50].replace("\n"," ")))
    print("   A=%s"%(r["answer"] or "")[:90].replace("\n"," | "))
con.close()
