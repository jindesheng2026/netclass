# -*- coding: utf-8 -*-
import os, sys, collections
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
MEDIA = r"E:\jin\netclass\data\media"
for rid in (25131, 25139):
    d = os.path.join(MEDIA, str(rid))
    print("=== rid", rid, "exists", os.path.isdir(d))
    if not os.path.isdir(d): continue
    sz = collections.Counter(); whites = []
    for fn in os.listdir(d):
        p = os.path.join(d, fn)
        if not os.path.isfile(p): continue
        try:
            with Image.open(p) as im: w, h = im.size
            import numpy as np
            a = np.array(im.convert("L")); dark = (a < 200).mean()
        except Exception:
            w, h, dark = 0, 0, 1
        sz[(w, h)] += 1
        if dark < 0.02: whites.append((fn, w, h, round(float(dark), 3)))
    print("  尺寸分布:", dict(sz))
    print("  近空白图:", len(whites))
    for x in whites[:8]: print("   ", x)
