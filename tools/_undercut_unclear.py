# -*- coding: utf-8 -*-
"""抽样看 unclear / answerfile 两类到底是什么卷。"""
import sqlite3, sys, os, csv, random
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = list(csv.DictReader(open(r"data\export\欠切_扫描.csv", encoding="utf-8-sig")))
random.seed(5)
for v in ("unclear", "answerfile"):
    pool = [r for r in rows if r["verdict"] == v]
    print("\n########", v, len(pool))
    for r in random.sample(pool, min(3, len(pool))):
        res = c.execute("SELECT path,name FROM resources WHERE id=?", (int(r["rid"]),)).fetchone()
        print("\n=== %s %s | maxnum=%s stem=%s re_q=%s re_good=%s re_bad=%s"
              % (r["rid"], (res["name"] or "")[:44], r["maxnum"], r["stemlines"], r["re_q"], r["re_good"], r["re_bad"]))
        try:
            lines, _ = extract_text_lines(res["path"], media_dir=None, prefix='r')
            lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
        except Exception:
            print("  读失败")
            continue
        body = [x for x in lines if x.strip()]
        for k in range(min(10, len(body))):
            print("   %s" % body[k][:72])
