# -*- coding: utf-8 -*-
import sqlite3, os, sys, hashlib
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
for qid in (1938690,1938699,2194485,1938701,2194480):
    r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n=== #%d seq=%s [%s] pool=%s ==="%(r["id"],r["seq"],r["qtype"],r["pickable"]))
    print("干:",nz(r["stem"]))
    print("答:",repr(nz(r["answer"])))
    print("析:",nz(r["analysis"]))
    h=hashlib.md5(nz(r["stem"]).encode()).hexdigest()[:10]
    print("stem_md5:",h)
con.close()
