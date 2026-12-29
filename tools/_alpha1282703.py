# -*- coding: utf-8 -*-
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import os
d = r"E:\jin\netclass\data\media\26606"
for n in ["p26606_022.png","p26606_023.png","p26606_025.png"]:
    p = os.path.join(d, n)
    im = Image.open(p).convert("RGBA")
    a = im.getchannel("A")
    hist = a.histogram()
    tot = im.size[0]*im.size[1]
    transparent = sum(hist[:16]) / tot
    opaque = sum(hist[240:]) / tot
    g = im.convert("L")
    px = g.tobytes()
    dark = sum(1 for v in px if v < 160) / len(px)
    # 白底合成
    bg = Image.new("RGBA", im.size, (255,255,255,255))
    comp = Image.alpha_composite(bg, im).convert("L")
    cp = comp.tobytes()
    cdark = sum(1 for v in cp if v < 160) / len(cp)
    clight = sum(1 for v in cp if v > 200) / len(cp)
    print(n, im.size, "透明%%=%.1f 不透明%%=%.1f" % (transparent*100, opaque*100),
          "原L暗%%=%.1f" % (dark*100), "白底后暗%%=%.1f 亮%%=%.1f" % (cdark*100, clight*100))
