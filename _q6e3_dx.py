# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
from docx import Document
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=1648137").fetchone()[0]
doc = Document(path)
ps = [p.text for p in doc.paragraphs]
for i, t in enumerate(ps):
    if u"吴江" in t or (u"﹣" in t and u"8" in t):
        print("--- para %d ---" % i)
        for j in range(max(0, i - 1), min(len(ps), i + 5)):
            print("  [%d] %r" % (j, ps[j]))
        break
