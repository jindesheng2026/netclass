# -*- coding: utf-8 -*-
from PIL import Image
import os, numpy as np
MED = r"E:\jin\netclass\data\media\742728"
SRC = os.path.join(MED, "p742728_p6_1.png")
im = Image.open(SRC).convert("L")
a = np.array(im)
W, H = im.size
ink = (a < 128).sum(axis=0)          # 每列黑像素数
# 找连续空白列（ink==0）
blank = ink == 0
runs, s = [], None
for x in range(W):
    if blank[x]:
        if s is None: s = x
    else:
        if s is not None:
            if x - s >= 12: runs.append((s, x))
            s = None
if s is not None and W - s >= 12: runs.append((s, W))
print("空白带:", runs)
