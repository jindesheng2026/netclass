# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
for qid in (124368,124392,125898,125928,233627,233662,233817,233851):
    r=con.execute("SELECT id,stem,answer,analysis,options,images FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d 答:%s 析长=%d"%(r["id"],nz(r["answer"])[:14],len(nz(r["analysis"]))))
    print("  干:",nz(r["stem"])[:40])
    print("  选:",nz(r["options"])[:80])
    print("  图:",nz(r["images"])[:60])
con.close()
