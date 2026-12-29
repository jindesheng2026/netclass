# -*- coding: utf-8 -*-
from PIL import Image

for p in (r"E:\jin\netclass\data\media\14794\p14794_004.png",
          r"E:\jin\netclass\data\media\728141\p728141_015.png",
          r"E:\jin\netclass\data\media\740415\p740415_036.png"):
    im = Image.open(p).convert('RGB')
    w, h = im.size
    px = list(im.getdata())
    dark = sum(1 for c in px if sum(c) < 240)
    print(p, im.size, 'ink=%.2f' % (dark / len(px)))
