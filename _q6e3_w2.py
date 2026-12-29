# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2145091").fetchone()[0]
    doc = fitz.open(path)
    for pi in range(doc.page_count):
        txt = doc[pi].get_text()
        if (u"或" in txt and u"23" in txt and u"17" in txt) or u"5m" in txt:
            print("p%d" % (pi + 1))
            for ln in txt.split("\n"):
                if u"5m" in ln or u"23" in ln or u"|" in ln:
                    print("    ", repr(ln))
    doc.close()
