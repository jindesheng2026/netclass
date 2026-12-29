# -*- coding: utf-8 -*-
import sys, os, sqlite3
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
for rid in (1794,20756,12379,28795):
    rs=con.execute("SELECT id,qtype,stem,answer,analysis,options FROM questions WHERE resource_id=? AND pickable=1 ORDER BY id",(rid,)).fetchall()
    print("\n=== rid=%d 题=%d ==="%(rid,len(rs)))
    for r in rs:
        print(" #%d[%s] 答:[%s] 解:[%s] 选:[%s]"%(r['id'],r['qtype'],nz(r['answer'])[:16],nz(r['analysis'])[:16],nz(r['options'])[:16]))
        print("    干:",nz(r['stem'])[:70].replace("\n"," "))
con.close()
