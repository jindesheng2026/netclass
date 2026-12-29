# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.has_answer FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='ha_hold_review' AND f.active=1 AND q.pickable=1
ORDER BY q.id LIMIT 30""").fetchall()
for r in rows:
    a=r["answer"] or ""; han=len(re.findall(u"[一-龥]",a))
    print("#%d [%s] ha=%d han=%d A=%s S=%s"%(r["id"],r["qtype"],r["has_answer"],han,repr(a[:30]),(r["stem"] or "")[:30].replace("\n"," ")))
con.close()
