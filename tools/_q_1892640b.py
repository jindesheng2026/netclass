# -*- coding: utf-8 -*-
"""同卷 734479 全部题：看是不是整卷公式都被拍扁"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,seq,qtype,has_answer,stem,answer FROM questions WHERE resource_id=734479 ORDER BY seq").fetchall()
print("共", len(rows), "题")
for r in rows[:30]:
    s = (r["stem"] or "").replace("\n", "⏎")
    print("%-8s #%-3s %-6s ha%d  %s" % (r["id"], r["seq"], r["qtype"], r["has_answer"], s[:110]))
