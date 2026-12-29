# -*- coding: utf-8 -*-
"""两项盘点：failed 卷残题 + 无答案题里「解析内嵌答案」形态"""
import os, re, sqlite3, collections
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db")
conn.row_factory = sqlite3.Row

print("=== 状态分布 ===")
for r in conn.execute("SELECT parse_status s, COUNT(*) n FROM resources GROUP BY parse_status ORDER BY n DESC"):
    print("  %-10s %6d" % (r["s"], r["n"]))

print("\n=== failed 卷与残题 ===")
rows = conn.execute("SELECT id, name, parse_status, parse_msg FROM resources WHERE parse_status='failed'").fetchall()
print("failed 卷数", len(rows))
withq = 0; total = 0
det = []
for r in rows:
    n = conn.execute("SELECT COUNT(*) n FROM questions WHERE resource_id=?", (r["id"],)).fetchone()["n"]
    total += n
    if n:
        withq += 1
        det.append((r["id"], n, r["name"] or "", r["parse_msg"] or ""))
print("有题的 failed 卷", withq, "空题", len(rows) - withq, "残题总数", total)
for d in sorted(det, key=lambda x: -x[1])[:15]:
    print("  卷 %-8s 题 %-4d %-46s | %s" % (d[0], d[1], d[2][:44], d[3][:26]))
