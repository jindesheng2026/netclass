# -*- coding: utf-8 -*-
"""看原卷某页图块的 bbox（x 坐标）"""
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    p, name = c.execute("select path, name from resources where id=740951").fetchone()
print("卷:", name, "\n路径:", p, os.path.exists(p))
doc = fitz.open(p)
pg = doc[7]  # p8 索引 7
print("页宽高:", pg.rect)
info = pg.get_image_info(xrefs=True)
print("图块数:", len(info))
for i, z in enumerate(info):
    b = z["bbox"]
    print("  [%d] x0=%-7.1f y0=%-7.1f x1=%-7.1f y1=%-7.1f  w=%-6.1f h=%-6.1f xref=%s" % (
        i, b[0], b[1], b[2], b[3], b[2] - b[0], b[3] - b[1], z.get("xref")))
doc.close()
