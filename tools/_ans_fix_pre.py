# -*- coding: utf-8 -*-
"""纠错：确认错配的答案回滚成「待补」，宁缺勿错"""
import sqlite3, sys, json, time, os
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
for rid in (9328, 9762, 9655):
    r = c.execute("SELECT id,name,question_count,answer_count,parse_status FROM resources WHERE id=?", (rid,)).fetchone()
    print(rid, r["name"][:40], "题", r["question_count"], "答案", r["answer_count"], r["parse_status"])
    for q in c.execute("SELECT seq,qtype,answer FROM questions WHERE resource_id=? AND has_answer=1 ORDER BY seq", (rid,)):
        pass
print()
print("9762 有答案题数:", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=9762 AND has_answer=1").fetchone()[0])
print("9762 全部题数:", c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=9762").fetchone()[0])
