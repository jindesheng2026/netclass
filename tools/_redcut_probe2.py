# -*- coding: utf-8 -*-
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import os, sys
def analyze(fp):
    try:
        im = Image.open(fp); W, H = im.size
        if H < 400 or W < 700 or W * H > 4.0e7: return None
        im = im.convert("RGB")
    except Exception as e:
        return None
    sc = 700.0 / W
    im = im.resize((700, max(1, int(H * sc))))
    w, h = im.size; px = im.load()
    red = lambda c: c[0] > 140 and c[1] < 110 and c[2] < 110
    blk = lambda c: c[0] < 110 and c[1] < 110 and c[2] < 110
    rn = bn = tot = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            cc = px[x, y]; tot += 1
            if red(cc): rn += 1
            elif blk(cc): bn += 1
    cut = None
    for y in range(int(h * 0.25), h):
        rc = sum(1 for x in range(0, w, 2) if red(px[x, y]))
        if rc > (w / 2) * 0.03: cut = y; break
    return dict(red=round(rn/max(tot,1),4), black=round(bn/max(tot,1),4), cut=(round(cut/h,3) if cut else None))
for fn in ["p738497_p10_2.png","p738497_p11_2.png"]:
    print(fn, analyze(os.path.join(r"E:\jin\netclass\data\media\738497", fn)))
