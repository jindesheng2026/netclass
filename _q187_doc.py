# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0, r"E:\jin\netclass")
import db
from docx import Document
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    p = c.execute("select path from resources where id=733710").fetchone()[0]
print("路径:", p, "存在:", os.path.exists(p))
d = Document(p)
paras = [x.text.strip() for x in d.paragraphs if x.text.strip()]
print("段落数:", len(paras))
# 找 702/703/704
for i, t in enumerate(paras):
    if re.match(r"^7\d\d[．.]", t):
        print("\n--- [%d] %s" % (i, t[:300]))
        for j in range(i + 1, min(i + 8, len(paras))):
            print("   [%d] %s" % (j, paras[j][:300]))
