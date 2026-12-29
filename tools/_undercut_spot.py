# -*- coding: utf-8 -*-
"""抽 4 卷 reparse_ok，对比「库内现有题」与「重解题」，人工判断重解质量。"""
import sqlite3, sys, os, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import parser as P
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = [r for r in csv.DictReader(open(r"data\export\欠切_汇总.csv", encoding="utf-8-sig"))
        if r["verdict"] == "reparse_ok"]
best = sorted(rows, key=lambda x: -int(x["est_gain"]))[:4]
for r in best:
    res = c.execute("SELECT path,name,subject FROM resources WHERE id=?", (int(r["rid"]),)).fetchone()
    print("\n==== 卷%s %s | 库内%s 重解%s" % (r["rid"], (res["name"] or "")[:46], r["q"], r["re_good"]))
    old = c.execute("SELECT seq,substr(stem,1,54) s,has_answer FROM questions WHERE resource_id=? ORDER BY seq",
                    (int(r["rid"]),)).fetchall()
    print("  现有:")
    for q in old[:5]:
        print("    seq%-3d ans=%d %s" % (q["seq"], q["has_answer"], (q["s"] or "").replace("\n", " ")[:48]))
    lines, _ = extract_text_lines(res["path"], media_dir=None, prefix='r')
    lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    qs = P.parse_lines(P.clean_lines(lines), subject=res["subject"] or "")
    print("  重解:")
    for q in qs[:8]:
        print("    seq%-3d ans=%s %s" % (q.get("seq"), 1 if (q.get("answer") or "").strip() else 0,
                                        (q.get("stem") or "").replace("\n", " ")[:48]))
