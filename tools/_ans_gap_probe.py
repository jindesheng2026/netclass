# -*- coding: utf-8 -*-
"""对 strong（有独立答案区标题）的卷，看 detect_answer_start 到底怎么判的"""
import sqlite3, sys, os, csv, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import parser as P
from textkit import extract_text_lines

rows = []
with open(r"data\export\答案漏抓_扫描.csv", encoding="utf-8-sig") as f:
    for ln in csv.DictReader(f):
        if ln["verdict"] == "strong":
            rows.append(ln)
print("strong 已扫到", len(rows))
c = sqlite3.connect(r"data\app.db")
seen_subj = {}
pick = []
for r in rows:
    if seen_subj.get(r["subject"], 0) < 2:
        seen_subj[r["subject"]] = seen_subj.get(r["subject"], 0) + 1
        pick.append(r)
pick = pick[:8]
for r in pick:
    rid = int(r["rid"])
    path = c.execute("SELECT path FROM resources WHERE id=?", (rid,)).fetchone()[0]
    lines, _ = extract_text_lines(path, media_dir=None)
    lines = P._comma_numbering(lines)
    lines = P._score_numbering(lines)
    lines2 = P._mark_special_labels(lines)
    pos = P.detect_answer_start(lines2)
    # 手工找最多的答案标题位置
    head_pos = [i for i, x in enumerate(lines2) if P.ANS_HEAD.match(x)]
    print("\n#%s %s 行%d 答案标题%d处 %s" % (rid, r["subject"], len(lines2), len(head_pos), r["name"][:34]))
    print("   detect →", pos, "；标题行位置", head_pos[:6], "；占比", [round(i / max(1, len(lines2)), 2) for i in head_pos[:6]])
    if head_pos:
        i = head_pos[0]
        print("   标题行:", lines2[i][:50])
        print("   后 6 行:", [x[:28] for x in lines2[i + 1:i + 7]])
