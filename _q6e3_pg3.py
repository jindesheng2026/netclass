# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
OUT = r"E:\jin\netclass\data\export"
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2145091").fetchone()[0]
    doc = fitz.open(path)
    pg = doc[6]
    pix = pg.get_pixmap(dpi=200)
    fn = os.path.join(OUT, "q2145091_p7_20261214.png")
    pix.save(fn)
    print("→", fn, pix.width, pix.height)
    doc.close()
