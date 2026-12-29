# -*- coding: utf-8 -*-
import sqlite3, os
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
ids = [1202005,1202870,1202866,1698862,1701473,1776378,1784477,1588278,1197378,2192980,1202729,1203158]
for qid in ids:
    db = con.execute("SELECT stem,answer,analysis,qtype FROM questions WHERE id=?", (qid,)).fetchone()
    print("="*72)
    print("#", qid, db["qtype"])
    print("【题干】", repr(db["stem"]))
    print("【答案】", repr(db["answer"]))
con.close()
