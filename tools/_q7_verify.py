import os, sys, json
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np

def classify(p):
    im = Image.open(p).convert("RGB")
    a = np.asarray(im)
    h, w, _ = a.shape
    mean = a.mean(axis=2)
    thresh = ((mean >= 230) & (mean <= 248)).mean(axis=1) > 0.55
    best = (0, 0, 0)
    i = 0
    while i < h:
        if thresh[i]:
            j = i
            while j < h and thresh[j]: j += 1
            if j - i > best[0]: best = (j - i, i, j)
            i = j
        else:
            i += 1
    glen, gs, ge = best
    red = ((a[:, :, 0] > 130) & (a[:, :, 1] < 120) & (a[:, :, 2] < 120))
    redn = int(red.sum())
    if gs >= 40 and glen >= 60 and int(red[gs:].sum()) > max(120, w * 0.04):
        upper_dark = int((mean[:gs] < 110).sum())
        return ("A" if upper_dark > w * 0.002 else "B"), gs, glen, redn, (w, h)
    if gs < 40 and glen >= h * 0.7 and redn > max(200, w * h * 0.002):
        return "B", gs, glen, redn, (w, h)
    return None, gs, glen, redn, (w, h)

tests = [
    ("#1859701 原图(A?)", r"data\backup\imgs_1859701\p732123_p1_2.png"),
    ("#1859701 裁后(应None)", r"data\media\732123\p732123_p1_2.png"),
    ("#1859664 解析图(B?)", r"data\media\732140\p732140_p6_1.png"),
    ("#1804753 抽样", r"data\media\729810\p729810_p40_1.png"),
    ("#1871234 抽样", r"data\media\732605\p732605_p4_2.png"),
]
for name, p in tests:
    print(name, "->", classify(p))
