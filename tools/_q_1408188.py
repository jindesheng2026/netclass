# -*- coding: utf-8 -*-
"""单题诊断：1408188 + 所在卷"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("""SELECT q.*, r.name AS paper, r.grade AS rgrade, r.subject AS rsubj, r.category, r.edition, r.path
                 FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""", (1408188,)).fetchone()
if not q:
    print("无此题"); sys.exit()
d = dict(q)
for k in ("id", "resource_id", "seq", "qtype", "grade" if "grade" in d else "", "rgrade", "rsubj", "category", "edition", "has_answer", "kp", "txt_bad", "pickable"):
    if k:
        print("%-12s %s" % (k, d.get(k)))
print("卷名:", d.get("paper"))
print("路径:", d.get("path"))
print("--- stem ---")
print((d.get("stem") or "")[:700])
print("--- answer ---")
print((d.get("answer") or "")[:300])
n = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?", (d["resource_id"],)).fetchone()[0]
print("该卷题数:", n)
print("--- 该卷前 12 题 ---")
for r in c.execute("SELECT id,seq,substr(stem,1,60) s FROM questions WHERE resource_id=? ORDER BY seq LIMIT 12", (d["resource_id"],)):
    print("#%-3s %-8s %s" % (r["seq"], r["id"], (r["s"] or "").replace("\n", " ")))
