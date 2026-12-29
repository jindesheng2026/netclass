# -*- coding: utf-8 -*-
from PIL import Image
import os, sys
def analyze(fp):
    im = Image.open(fp).convert("RGB")
    W, H = im.size
    sc = 700.0 / W
    im = im.resize((700, max(1, int(H * sc))))
    w, h = im.size
    px = im.load()
    def red(c): return c[0] > 140 and c[1] < 110 and c[2] < 110
    def black(c): return c[0] < 110 and c[1] < 110 and c[2] < 110
    half = int(h * 0.45)
    rn = bn = 0; rt = bt = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            c = px[x, y]
            if red(c): rn += 1
            elif black(c): bn += 1
            if y < half: bt += 1
    tot = sum(1 for y in range(0, h, 2)) * sum(1 for x in range(0, w, 2))
    # 找第一条明显带红的扫描行
    cut = None
    for y in range(int(h*0.25), h):
        rc = sum(1 for x in range(0, w, 2) if red(px[x, y]))
        if rc > (w/2) * 0.03:
            cut = y; break
    return dict(size=(W, H), red=round(rn/max(tot,1), 4), black=round(bn/max(tot,1), 4),
                cut_ratio=(round(cut/h, 3) if cut else None))
for fn in ["p738497_p10_2.png", "p738497_p11_2.png"]:
    fp = os.path.join(r"E:\jin\netclass\data\media\738497", fn)
    print(fn, analyze(fp))
