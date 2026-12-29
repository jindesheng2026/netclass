# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2084357").fetchone()[0]
doc = fitz.open(path)
pg = doc[14]
for kw in (u"29.", u"意义是", u"x 3", u"的值为", u"ad"):
    rs = pg.search_for(kw)
    print("%-8r" % kw, [(round(r.x0,1), round(r.y0,1), round(r.x1,1), round(r.y1,1)) for r in rs])
# 列出 y 在 150~200 之间的所有图块
print("\n--- page rect ---", pg.rect)
for b in pg.get_text("dict")["blocks"]:
    if b["type"] == 1:
        print("  IMG block", [round(x,1) for x in b["bbox"]])
doc.close()
