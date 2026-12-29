# -*- coding: utf-8 -*-
"""读 737221 docx 定位「DE∥BC」题"""
import os, re, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
p = c.execute("SELECT path FROM resources WHERE id=737221").fetchone()[0]
print("path:", p)
import docx
d = docx.Document(p)
paras = [x.text.strip() for x in d.paragraphs]
print("段落数", len(paras))
for i, t in enumerate(paras):
    if "DE" in t and "BC" in t and ("面积" in t or "△" in t):
        print("\n--- 段落 %d ---" % i)
        for j in range(max(0, i - 2), min(len(paras), i + 4)):
            print("  [%d] %s" % (j, paras[j][:300]))
