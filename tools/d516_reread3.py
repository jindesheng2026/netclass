# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
for qid in (368014, 1069246):
    db = con.execute("SELECT stem,answer,options,analysis,qtype,images FROM questions WHERE id=?", (qid,)).fetchone()
    print("="*72)
    print("#", qid, db["qtype"])
    print("【题干】", repr(db["stem"]))
    print("【答案】", repr(db["answer"]))
    print("【选项】", repr((db["options"] or "")[:100]))
    print("【解析】", repr((db["analysis"] or "")[:160]))
    print("【图】", repr((db["images"] or "")[:100]))
con.close()
