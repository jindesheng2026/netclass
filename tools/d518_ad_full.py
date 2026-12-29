# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
ids = [int(x) for x in sys.argv[1:]] or [2123628,2159225,363124,450895,376707,1314105,2175837]
for qid in ids:
    r=con.execute("SELECT id,stem,options,answer FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: continue
    print("="*80)
    print("#%d" % qid)
    print("[STEM]")
    print(r["stem"])
    print("[OPT]", (r["options"] or "")[:120])
    print("[ANS]", (r["answer"] or "")[:60])
con.close()
