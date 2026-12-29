# -*- coding: utf-8 -*-
import sqlite3, os
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IDS=(233144,296579,335481,583935,596220,807050,837850,1036285,1071251,1072602,1075260,1136084,1136517)
for qid in IDS:
    r=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    print("#%d rid=%s [%s] ha=%d 答:[%s] 析长%d | %s"%(qid,r["resource_id"],r["qtype"],r["has_answer"],(r["answer"] or "")[:10],len(r["analysis"] or ""),(r["stem"] or "").replace("\n"," ")[:40]))
con.close()
