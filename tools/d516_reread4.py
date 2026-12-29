# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
for qid in (1196197,):
    db = con.execute("SELECT stem,answer,options,analysis,qtype FROM questions WHERE id=?", (qid,)).fetchone()
    print("#", qid, db["qtype"])
    print("【题干】", repr(db["stem"]))
    print("【答案】", repr(db["answer"]))
    print("【解析】", repr((db["analysis"] or "")[:300]))
con.close()
