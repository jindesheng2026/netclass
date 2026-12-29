# -*- coding: utf-8 -*-
"""渲染题 1925572 题干里 ¹ / £ 所在小块，肉眼确认 Symbol 映射"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
p = c.execute("SELECT path FROM resources WHERE id=736727").fetchone()["path"]
doc = fitz.open(p)
targets = []
for i, page in enumerate(doc):
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0: continue
        for l in b["lines"]:
            for s in l["spans"]:
                if s["font"] == "SymbolMT" and any(ch in s["text"] for ch in ("¹", "£", "³")):
                    targets.append((i, s["bbox"], s["text"]))
print("SymbolMT 命中", len(targets), "处")
shots = []
for i, bbox, t in targets[:6]:
    r = fitz.Rect(bbox[0] - 40, bbox[1] - 8, bbox[2] + 60, bbox[3] + 8)
    pix = doc[i].get_pixmap(clip=r, dpi=300)
    fn = r"data\export\_sym_%d_%d.png" % (i, len(shots))
    pix.save(fn)
    shots.append((fn, t, i))
    print("存", fn, "字符", repr(t))
