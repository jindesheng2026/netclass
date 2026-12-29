# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    p = c.execute("select path from resources where id=732681").fetchone()[0]
doc = fitz.open(p)
for pi in range(doc.page_count):
    t = doc[pi].get_text()
    head = t.replace("\n", " ").strip()[:90]
    print("p%-2d %s" % (pi + 1, head))
doc.close()
