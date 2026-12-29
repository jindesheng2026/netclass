# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
OUT = r"E:\jin\netclass\data\export"
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    p = c.execute("select path from resources where id=732681").fetchone()[0]
doc = fitz.open(p)
print("页数:", doc.page_count)
for pi in range(min(4, doc.page_count)):
    pix = doc[pi].get_pixmap(dpi=180)
    fn = os.path.join(OUT, "q1872964_p%d_20261214.png" % (pi + 1))
    pix.save(fn)
    print("→", fn, pix.width, pix.height)
    txt = doc[pi].get_text()
    print("  前120字:", repr(txt[:120]))
doc.close()
