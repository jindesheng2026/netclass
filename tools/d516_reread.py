# -*- coding: utf-8 -*-
import sqlite3, os, textwrap
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
for qid in (1289595, 1562643, 2094977, 2175123):
    db = con.execute("SELECT stem,answer,options,analysis,qtype FROM questions WHERE id=?", (qid,)).fetchone()
    print("="*70)
    print("#", qid, db["qtype"])
    print("【题干】", repr(db["stem"]))
    print("【答案】", repr(db["answer"]))
    print("【选项】", repr((db["options"] or "")[:120]))
    print("【解析】", repr((db["analysis"] or "")[:200]))
con.close()
