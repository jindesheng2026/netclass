# -*- coding: utf-8 -*-
import sys, json, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
r = c.execute("SELECT * FROM paper_drafts WHERE id=689").fetchone()
print("列:", r.keys())
cfg = r["cfg"] if "cfg" in r.keys() else None
print("cfg:", (cfg or "")[:300])
qs = json.loads(r["questions"]) if r["questions"] else []
print("题数", len(qs))
for i, q in enumerate(qs, 1):
    if isinstance(q, dict):
        print(i, q.get("kind"), q.get("sub"), q.get("score"), (q.get("stem") or "")[:70].replace("\n"," "))
    else:
        print(i, q)
