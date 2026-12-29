# -*- coding: utf-8 -*-
"""单题诊断：1925572 各类不等号/关系符号"""
import os, re, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("""SELECT q.*, r.name AS paper, r.subject AS rsubj, r.grade, r.path
                 FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""", (1925572,)).fetchone()
if not q:
    print("无此题"); sys.exit()
d = dict(q)
for k in ("id", "resource_id", "seq", "qtype", "rsubj", "grade", "has_answer", "qtype"):
    print("%-12s %s" % (k, d.get(k)))
print("卷:", d.get("paper"))
for f in ("stem", "options", "answer", "analysis"):
    v = d.get(f) or ""
    print("\n--- %s (%d) ---" % (f, len(v)))
    print(v[:900])
    for sym in ("≠", "≤", "≥", "≡", "∕", "⩽", "⩾", "≤", "≦", "≧", "≠"):
        if sym in v:
            print("   [%s] ×%d" % (sym, v.count(sym)))
