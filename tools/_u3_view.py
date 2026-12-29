# -*- coding: utf-8 -*-
"""查看用户报的 3 道题"""
import os, sqlite3, json
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1258604, 1780070, 1933220):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    if not q:
        print("#%s 不存在" % qid); continue
    r = c.execute("SELECT id, name, subject, stage, grade, path FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
    print("=" * 70)
    print("#%s  卷%s %s" % (qid, r["id"], r["name"][:60]))
    print("  %s/%s/%s | seq=%s qtype=%s pickable=%s has_answer=%s cond_bad=%s tb=%s"
          % (r["subject"], r["stage"], r["grade"], q["seq"], q["qtype"], q["pickable"], q["has_answer"], q["cond_bad"], q["txt_bad"]))
    print("  --- STEM ---")
    print(q["stem"])
    print("  --- OPTIONS ---")
    print(q["options"])
    print("  --- ANSWER ---")
    print(repr(q["answer"]))
    print("  --- ANALYSIS ---")
    print(q["analysis"])
