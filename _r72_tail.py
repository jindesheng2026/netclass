# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (1611852,1674769,1801818):
    r=c.execute("""SELECT q.id,q.stem,q.answer,r.subject FROM questions q
     JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(qid,)).fetchone()
    s=r['stem'] or ""
    print("="*18,"#",qid,r['subject'],"len",len(s))
    for kw in ("方法总结","解题技巧"):
        i=s.find(kw)
        if i>=0: print(f"  [{kw}] @{i}/{len(s)} 尾段: …{s[i-30:i+80]!r}")
c.close()
