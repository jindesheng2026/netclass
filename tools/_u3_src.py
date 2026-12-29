# -*- coding: utf-8 -*-
"""在三道题的源卷里定位原文"""
import os, re, sqlite3
import fitz
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

def dump(rid, pats, ctx=260, maxhits=3):
    r = c.execute("SELECT path, ext, name FROM resources WHERE id=?", (rid,)).fetchone()
    print("\n### 卷%s %s" % (rid, r["name"][:50]))
    if r["ext"] != ".pdf":
        print("  ext=%s，跳过" % r["ext"]); return
    doc = fitz.open(r["path"])
    for i, pg in enumerate(doc):
        t = re.sub(r"\s+", " ", pg.get_text())
        for pat in pats:
            for m in re.finditer(pat, t):
                print("  [p%d] …%s…" % (i + 1, t[max(0, m.start() - 60): m.start() + ctx]))
                break
    doc.close()

dump(17044, [r"若 ?= ?，则", r"x ?− ?y", r"4 ?7"], 300)
dump(737022, [r"mn ?\+ ?2m", r"1 ?3 ?$", r"分解因式"], 200)
