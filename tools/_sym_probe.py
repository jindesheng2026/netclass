# -*- coding: utf-8 -*-
"""看 PDF 里 ¹ £ 这些字符用的是哪个字体，确认 Symbol 映射"""
import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
p = c.execute("SELECT path FROM resources WHERE id=736727").fetchone()["path"]
doc = fitz.open(p)
seen = {}
for i, page in enumerate(doc):
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0: continue
        for l in b["lines"]:
            for s in l["spans"]:
                t = s["text"]
                if any(ch in t for ch in ("¹", "£", "¥", "³", "²", "±", "×", "÷", "°", "›", "‹", "≠", "≤", "≥")):
                    key = (s["font"], tuple(sorted({ch for ch in t if ch in "¹£¥³²±×÷°›‹≠≤≥"})), s["size"])
                    if key not in seen:
                        seen[key] = (i, t[:60])
for k, v in seen.items():
    print("字体 %-40s 字符 %s size%-5s 首见页%d: %r" % (k[0], "".join(k[1]), k[2], v[0], v[1]))
print("\n对照：Symbol 字体常见码位")
print("  0xA3=≤ 0xA4=∕ 0xA5=≥ 0xB9=≠ 0xB1=± 0xB2=² 0xB3=³")
