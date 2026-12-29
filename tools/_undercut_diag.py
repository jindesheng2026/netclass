# -*- coding: utf-8 -*-
"""诊断：抽 15 卷欠切卷，跑 parse_lines，看「正文题号数 vs 解析出题数」，
并打印 detect_answer_start 的位置，判断是答案区误判还是切分失败。"""
import sqlite3, sys, os, re, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import parser as P
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = [r for r in csv.DictReader(open(r"data\export\欠切_扫描.csv", encoding="utf-8-sig"))
        if r["verdict"] == "undercut"]
print("欠切已扫出:", len(rows))
for r in rows[:15]:
    res = c.execute("SELECT path,name,subject FROM resources WHERE id=?", (int(r["rid"]),)).fetchone()
    try:
        lines, _ = extract_text_lines(res["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception as e:
        print("readfail", r["rid"], e)
        continue
    cl = P.clean_lines(lines)
    st = P.detect_answer_start(cl)
    qs = P.parse_lines(cl, subject=res["subject"] or "")
    print("\n卷%s %s | 行%d 正文题号%s 库内%s -> 重解%s | 答案区起=%s(%.0f%%)"
          % (r["rid"], (res["name"] or "")[:40], len(cl), r["maxnum"], r["q"], len(qs), st,
             -1 if st is None else st / max(1, len(cl)) * 100))
    for q in qs[:6]:
        print("   seq%s len%d %s" % (q.get("seq"), len(q.get("stem") or ""), (q.get("stem") or "").replace("\n", " ")[:60]))
