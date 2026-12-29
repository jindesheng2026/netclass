# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
SPLIT=re.compile(u"[；;。\n]")
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.flag='issue_r12_dup' AND f.active=1 AND q.pickable=1
ORDER BY q.id LIMIT 20""").fetchall()
for r in rows:
    ana=r["analysis"] or ""
    parts=[p.strip() for p in SPLIT.split(ana) if len(p.strip())>=12]
    seen=set(); dups=[]
    for p in parts:
        if p in seen: dups.append(p)
        seen.add(p)
    print("#%d rid=%s [%s] 重复%d 段 解析长%d"%(r["id"],r["resource_id"],r["qtype"],len(dups),len(ana)))
    for d in dups[:2]: print("     复:",d[:50])
con.close()
