# -*- coding: utf-8 -*-
from PIL import Image, ImageChops
p = r"E:\jin\netclass\data\export\题干混为题目_修复前后_20261214.png"
im = Image.open(p).convert("RGB")
# 底部裁到内容边界：行 底 20 行取色，找最后一行非背景
w, h = im.size
bg = im.getpixel((5, h - 5))
print("size:", w, h, "bg:", bg)
pix = im.load()
last = 0
for y in range(h - 1, -1, -1):
    row_nonbg = False
    for x in range(0, w, 6):
        c = pix[x, y]
        if abs(c[0] - bg[0]) + abs(c[1] - bg[1]) + abs(c[2] - bg[2]) > 12:
            row_nonbg = True; break
    if row_nonbg:
        last = y; break
im2 = im.crop((0, 0, w, min(h, last + 30)))
im2.save(p)
print("裁后:", im2.size)
