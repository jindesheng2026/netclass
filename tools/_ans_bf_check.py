# -*- coding: utf-8 -*-
"""抽查回填质量：看补进去的答案长什么样，是否配错题"""
import sqlite3, sys, csv, os
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\答案回填_明细.csv", encoding="utf-8-sig")))
rows = [r for r in rows if int(r["filled"] or 0) > 0]
rows.sort(key=lambda r: -int(r["filled"]))
print("已补卷", len(rows))
for r in rows[:3]:
    rid = int(r["rid"])
    print("\n=== #%s %s %s  补 %s 个（卷内 %s 题 → 现 %s 答案）"
          % (rid, r["subject"], r["name"][:30], r["filled"], r["q_before"], r["a_new"]))
    for q in c.execute("SELECT seq, qtype, substr(stem,1,46) s, substr(answer,1,52) a, has_answer, pickable "
                       "FROM questions WHERE resource_id=? AND has_answer=1 ORDER BY seq LIMIT 4", (rid,)):
        print("   第%-3s %-5s 题:%s" % (q["seq"], q["qtype"], q["s"].replace("\n", " ")))
        print("        答:%s  pickable=%s" % (q["a"].replace("\n", " "), q["pickable"]))
