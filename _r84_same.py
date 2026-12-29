# -*- coding: utf-8 -*-
import sqlite3, os, json, re
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
pat=re.compile(r"（共\s*\d+\s*小题|小题）")
for r in c.execute("SELECT id,seq,qtype,options FROM questions WHERE resource_id=732349 ORDER BY seq"):
    try: opts=json.loads(r['options'] or "[]")
    except Exception: continue
    for o in opts:
        if isinstance(o,str) and pat.search(o):
            print(r['id'],r['seq'],r['qtype'],"|",o[:120])
c.close()
