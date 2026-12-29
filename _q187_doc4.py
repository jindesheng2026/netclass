# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0, r"E:\jin\netclass")
import db
from docx import Document
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    p = c.execute("select path from resources where id=733719").fetchone()[0]
print("路径:", p, os.path.exists(p))
d = Document(p)
paras = [x.text.strip() for x in d.paragraphs if x.text.strip()]
print("段落:", len(paras))
for i, t in enumerate(paras):
    if ("宜昌" in t) or ("石拱桥" in t):
        for j in range(max(0, i - 2), min(i + 20, len(paras))):
            print("[%d] %s" % (j, paras[j][:300]))
        break
