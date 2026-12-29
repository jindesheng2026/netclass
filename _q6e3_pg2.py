# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
OUT = r"E:\jin\netclass\data\export"
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2147843").fetchone()[0]
    doc = fitz.open(path)
    for pno in (64,):
        pix = doc[pno - 1].get_pixmap(dpi=180)
        fn = os.path.join(OUT, "q2147843_p%d_20261214.png" % pno)
        pix.save(fn)
        print("→", fn)
    doc.close()
