# -*- coding: utf-8 -*-
import os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
d = r"E:\jin\netclass\data\media\26606"
for n in ["p26606_022.png","p26606_023.png","p26606_024.png","p26606_025.png","p26606_026.png"]:
    p = os.path.join(d, n)
    if os.path.exists(p):
        with Image.open(p) as im: print(n, im.size, im.mode, os.path.getsize(p))
    else:
        print(n, "MISSING")
