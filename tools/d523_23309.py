# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,qtype,stem,answer,analysis FROM questions WHERE resource_id=23309 AND pickable=1 ORDER BY id").fetchall()
for r in rows:
    refs=len(re.findall(r"【IMG:",(r["stem"] or "")+(r["answer"] or "")+(r["analysis"] or "")))
    print("#%d [%s] refs=%d S=%s | A=%s"%(r["id"],r["qtype"],refs,
        (r["stem"] or "")[:30].replace("\n"," "),(r["answer"] or "")[:14].replace("\n"," ")))
con.close()
