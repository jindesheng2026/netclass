# -*- coding: utf-8 -*-
"""failed 32 卷明细 + 无答案题里「解析内嵌答案」形态盘点"""
import os, re, sqlite3, collections, json
os.chdir(r"E:\jin\netclass")
conn = sqlite3.connect(r"data/app.db")
conn.row_factory = sqlite3.Row

print("=== failed 32 卷明细 ===")
for r in conn.execute("SELECT id, path, name, subject, parse_msg FROM resources WHERE parse_status='failed' ORDER BY id"):
    p = r["path"] or ""
    ok = os.path.exists(p) if p else False
    print("  卷 %-7s 源%-3s %-8s %-40s | %s" % (
        r["id"], "在" if ok else "缺", (r["subject"] or "")[:6], (r["name"] or "")[:38], (r["parse_msg"] or "")[:34]))

print("\n=== 无答案题总览 ===")
for r in conn.execute("""SELECT subject, COUNT(*) n FROM questions q JOIN resources r ON r.id=q.resource_id
                         WHERE q.has_answer=0 GROUP BY subject ORDER BY n DESC"""):
    print("  %-6s %6d" % (r["subject"] or "(空)", r["n"]))
