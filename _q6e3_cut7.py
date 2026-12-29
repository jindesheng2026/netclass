# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
from PIL import Image
import numpy as np
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    path = c.execute("select r.path from questions q join resources r on r.id=q.resource_id where q.id=2084357").fetchone()[0]
doc = fitz.open(path); pg = doc[14]
MED = r"E:\jin\netclass\data\media\732779"
DPI = 600; X0, Y0 = 250.0, 262.0
pix = pg.get_pixmap(dpi=DPI, clip=fitz.Rect(X0, Y0, 360.0, 322.0))
big = os.path.join(MED, "_raw_scan.png"); pix.save(big)
im = Image.open(big).convert("RGB")
print("大图", im.size)
# 直接按列段切：172..388, y 96..272
crop = im.crop((170, 94, 390, 274))
# pad 到比例 1.4（竖长，靠左右补白）
w, h = crop.size
r = w / float(h)
print("原始 crop", crop.size, "比例 %.2f" % r)
if r < 1.3:
    nw = int(h * 1.3)
    c2 = Image.new("RGB", (nw, h), (255,255,255)); c2.paste(crop, ((nw-w)//2, 0)); crop = c2
crop.save(os.path.join(MED, "q2084357_def.png"))
print("def", crop.size, "比例 %.2f" % (crop.size[0] / float(crop.size[1])))
doc.close()
