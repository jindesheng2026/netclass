# -*- coding: utf-8 -*-
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import os, sqlite3, json
MEDIA = r"E:\jin\netclass\data\media"; rid = 738497
src = os.path.join(MEDIA, str(rid), "p738497_p10_2.png")
im = Image.open(src).convert("RGB"); W, H = im.size
def first_red(im, W, H):
    sc = 700.0 / W
    sm = im.resize((700, int(H * sc))); w, h = sm.size; px = sm.load()
    red = lambda c: c[0] > 140 and c[1] < 110 and c[2] < 110
    for y in range(int(h * 0.30), h):
        if sum(1 for x in range(w) if red(px[x, y])) >= 4:
            return y / h
    return None
r = first_red(im, W, H)
print("红线比例", r)
cut = int(H * (r - 0.06)) if r else H
out = os.path.join(MEDIA, str(rid), "p738497_p10_2a.png")
im.crop((0, 0, W, cut)).save(out)
print("新尺寸", Image.open(out).size)


