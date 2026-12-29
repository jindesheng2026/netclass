# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

APP = r"E:\jin\netclass"
TMP = os.path.join(APP, "data", "export", "_g0tmp")
OUT = os.path.join(APP, "data", "export")

def sheet(rid, files, out, maxw=380):
    ims = []
    for f in files:
        fp = os.path.join(TMP, str(rid), f)
        if not os.path.exists(fp):
            print("  缺", f); continue
        im = Image.open(fp).convert("RGB")
        r = maxw / max(im.width, 1)
        im = im.resize((max(1,int(im.width*r)), max(1,int(im.height*r))), Image.LANCZOS)
        ims.append((f, im))
    H = sum(i.height + 26 for _, i in ims) + 10
    W = max([i.width for _, i in ims] + [200]) + 20
    canvas = Image.new("RGB", (W, H), (245,245,245))
    y = 6
    for name, im in ims:
        canvas.paste(im, (10, y))
        y += im.height + 26
    canvas.save(out)
    print("  ->", out, canvas.size, "共", len(ims), "张")

print("17648 题1176808 新绑定图：")
sheet(17648, ['g17648b_p1_1.png','g17648b_p1_2.png','g17648b_p1_3.png','g17648b_p1_4.png'], os.path.join(OUT,'_chk1176808.png'))
print("17648 题1176811 新绑定图：")
sheet(17648, ['g17648b_p1_5.png'], os.path.join(OUT,'_chk1176811.png'))
print("17786 题1178471 新绑定图：")
sheet(17786, ['g17786b_p1_2.png','g17786b_p1_3.png'], os.path.join(OUT,'_chk1178471.png'))
