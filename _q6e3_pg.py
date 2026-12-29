# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz

JOBS = [
    (2084357, [15, 22]),
    (2147843, [14, 63]),
    (2147194, [8]),
]
OUT = r"E:\jin\netclass\data\export"
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid, pages in JOBS:
        path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=?", (qid,)).fetchone()[0]
        doc = fitz.open(path)
        for pno in pages:
            pg = doc[pno - 1]
            pix = pg.get_pixmap(dpi=180)
            fn = os.path.join(OUT, "q%d_p%d_20261214.png" % (qid, pno))
            pix.save(fn)
            print("→", fn, pix.width, "x", pix.height)
        doc.close()
