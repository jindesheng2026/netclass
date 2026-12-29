# -*- coding: utf-8 -*-
"""目视验证 #2143492：原卷 p2 选项行 vs 4 张 png"""
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import pymupdf as fitz
from PIL import Image

OUT = r"E:\jin\netclass\data\export"
MEDIA = r"E:\jin\netclass\data\media\742666"
p = None
import db
with db.db() as c:
    p = c.execute("select path from resources where id=742666").fetchone()[0]
print("原卷:", p)
doc = fitz.open(p)
pg = doc[1]
# 裁 y 150-320 区域整行
clip = fitz.Rect(0, 130, pg.rect.width, 330)
pix = pg.get_pixmap(matrix=fitz.Matrix(2.2, 2.2), clip=clip)
row_png = os.path.join(OUT, "_q44_2143492_row.png")
pix.save(row_png)
print("行图:", row_png, pix.width, pix.height)
doc.close()

# 4 张 png 横向拼
imgs = ["p742666_p2_2.png", "p742666_p2_3.png", "p742666_p2_4.png", "p742666_p2_5.png"]
ims = [Image.open(os.path.join(MEDIA, f)) for f in imgs]
hgt = max(i.height for i in ims)
tot = sum(i.width for i in ims) + 12 * 3
canvas = Image.new("RGB", (tot, hgt), "white")
x = 0
for im in ims:
    canvas.paste(im, (x, 0)); x += im.width + 12
strip = os.path.join(OUT, "_q44_2143492_strip.png")
canvas.save(strip)
print("条图:", strip, canvas.size)
