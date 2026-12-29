# -*- coding: utf-8 -*-
from PIL import Image
import os
MED = r"E:\jin\netclass\data\media\742728"
SRC = os.path.join(MED, "p742728_p6_1.png")
im = Image.open(SRC).convert("RGB")
W, H = im.size
print("源", W, H)
cuts = [(0, 505), (505, 1012), (1012, W)]
for i, (x0, x1) in enumerate(cuts, 1):
    sub = im.crop((x0, 0, x1, H))
    sub = sub.crop(sub.getbbox())  # 去掉白边
    fn = os.path.join(MED, "p742728_p6_q%d.png" % i)
    sub.save(fn)
    print("图%d → %s %dx%d 比例 %.2f" % (i, fn, sub.width, sub.height, sub.width / float(sub.height)))
