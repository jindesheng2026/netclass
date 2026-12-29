# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
for qid in (1896327, 1626373, 1341783):
    r = con.execute("SELECT id,stem FROM questions WHERE id=?", (qid,)).fetchone()
    lines=[x for x in (r["stem"] or "").split("\n")]
    print("\n#%d 行数%d 尾3行:" % (qid, len(lines)))
    for L in lines[-3:]: print("   ", repr(L[:55]))
con.close()
