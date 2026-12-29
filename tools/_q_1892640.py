# -*- coding: utf-8 -*-
"""单题诊断：1892640 全文各字段"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
r = c.execute("""SELECT q.*, r.subject AS subj, r.name AS paper, r.path AS fpath, r.parse_msg
                 FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""", (1892640,)).fetchone()
if not r:
    print("题不存在"); sys.exit()
d = dict(r)
for k in ("id", "resource_id", "seq", "qtype", "subj", "paper", "fpath", "has_answer", "difficulty", "score", "pickable", "txt_bad", "txt_reason", "opts_bad", "cond_bad"):
    print("%-12s %s" % (k, d.get(k)))
for f in ("stem", "options", "answer", "analysis"):
    v = d.get(f) or ""
    print("--- %s (%d) ---" % (f, len(v)))
    print(v[:800])
