# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for flag in ("watermark_banner","tail_relic_clean"):
    print("\n========== %s =========="%flag)
    rows=con.execute("SELECT f.qid,f.detail,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.images FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid WHERE f.flag=? AND f.active=1 AND q.pickable=1 LIMIT 12",(flag,)).fetchall()
    for r in rows:
        print("\n#%d rid=%s [%s] %s"%(r["qid"],r["resource_id"],r["qtype"],(r["detail"] or "")[:40]))
        print(" 干:",(r["stem"] or "")[:90].replace("\n"," "))
        print(" 析:",(r["analysis"] or "")[:50].replace("\n"," "))
con.close()
