# -*- coding: utf-8 -*-
"""找出 6-10 区间里没扫到的卷（21 卷），看是不是超大文件。"""
import sqlite3, csv, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
done = {int(r["rid"]) for r in csv.DictReader(open(r"E:\jin\netclass\data\export\欠切_扫描_6_10.csv", encoding="utf-8-sig"))}
rows = c.execute("SELECT id,name,path,question_count FROM resources WHERE parse_status IN ('parsed','noanswer') AND question_count BETWEEN 6 AND 10").fetchall()
miss = [r for r in rows if r["id"] not in done]
print("未扫到:", len(miss))
import os
for r in miss[:25]:
    sz = os.path.getsize(r["path"]) / 1024 / 1024 if os.path.exists(r["path"]) else -1
    print("  %s %.1fMB %s题 %s" % (r["id"], sz, r["question_count"], (r["name"] or "")[:40]))
