# -*- coding: utf-8 -*-
import sqlite3, os, re, sys, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='stem_answer_shell' AND f.active=1 AND q.pickable=1
ORDER BY q.id LIMIT 30""").fetchall()
for r in rows:
    refs=len(re.findall(r"【IMG:",(r["stem"] or "")+(r["answer"] or "")+(r["analysis"] or "")))
    print("#%d rid=%s [%s] refs=%d S=%s A=%s"%(r["id"],r["resource_id"],r["qtype"],refs,
        (r["stem"] or "")[:34].replace("\n"," "),(r["answer"] or "")[:18].replace("\n"," ")))
con.close()
