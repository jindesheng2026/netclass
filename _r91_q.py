# -*- coding: utf-8 -*-
import sqlite3, os, json, sys
os.chdir(r"E:\jin\netclass")
qid=int(sys.argv[1])
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
if not r:
    print("NOT FOUND"); c.close(); raise SystemExit
d=dict(r)
for k in ("id","resource_id","seq","qtype","answer","has_answer","pickable","is_final","opts_bad","images","kp","sub","txt_bad","txt_reason"):
    print(f"[{k}] {d.get(k)}")
print("\n[stem]\n", d.get("stem"))
print("\n[options]\n", d.get("options"))
print("\n[analysis]\n", repr(d.get("analysis")))
rid=d["resource_id"]
res=c.execute("SELECT id,path,name,ext,parser_ver,parse_status FROM resources WHERE id=?",(rid,)).fetchone()
print("\n[resource]", dict(res) if res else None)
c.close()
