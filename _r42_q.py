# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
c.row_factory=sqlite3.Row
r=c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,
q.pickable,q.is_final,q.opts_bad,q.has_answer,q.images,r.name,r.dup_of,r.quality
FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=1965198""").fetchone()
if not r:
    print("NOT FOUND"); sys.exit()
for k in r.keys():
    v=r[k]
    if k in ("stem","options","answer","analysis"):
        print(f"== {k} =="); print(v); print()
    else:
        print(f"{k}: {v}")
c.close()
