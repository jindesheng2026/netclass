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
OUT = r"E:\jin\netclass\data\export"
# 先看整行放大
clip = fitz.Rect(10, 262, 420, 330)
pix = pg.get_pixmap(dpi=400, clip=clip)
fn = os.path.join(OUT, "_q2084357_row.png")
pix.save(fn)
print("→", fn, pix.width, pix.height)
doc.close()
