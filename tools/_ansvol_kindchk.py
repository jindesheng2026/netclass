# -*- coding: utf-8 -*-
"""抽查判定结果：各取 6 卷打印正文片段，人工校验判据。"""
import sqlite3, sys, os, csv, random
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
rows = list(csv.DictReader(open(r"data\export\答案卷_判定.csv", encoding="utf-8-sig")))
random.seed(3)
for v in ("answerfile", "paper", "unclear"):
    pool = [r for r in rows if r["verdict"] == v]
    print("\n########", v, len(pool))
    for r in random.sample(pool, min(3, len(pool))):
        res = c.execute("SELECT path,name FROM resources WHERE id=?", (int(r["rid"]),)).fetchone()
        print("\n=== 卷%s %s | nums=%s stem=%s pairs=%s head=%s" % (r["rid"], r["name"][:46],
                                                                   r["numlines"], r["stemlines"], r["anspairs"], r["anshead"]))
        try:
            lines, _ = extract_text_lines(res["path"], media_dir=None, prefix='r')
            lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
        except Exception as e:
            print("  读失败", e)
            continue
        body = [x for x in lines if x.strip()]
        for k in range(min(14, len(body))):
            print("   %s" % body[k][:76])
