# -*- coding: utf-8 -*-
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import os
p = r"E:\jin\netclass\data\media\738497\p738497_p10_2.png"
im = Image.open(p).convert("RGB"); W, H = im.size
sc = 700.0 / W
sm = im.resize((700, int(H * sc))); w, h = sm.size; px = sm.load()
red = lambda c: c[0] > 140 and c[1] < 110 and c[2] < 110
rows = []
for y in range(h):
    rc = sum(1 for x in range(w) if red(px[x, y]))
    if rc >= 4: rows.append((y, rc, round(y / h, 3)))
print("前 12 个有红字的行：")
for r in rows[:12]: print("  ", r)
print("总红行数", len(rows), "图片高", h, H)
