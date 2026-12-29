# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
APP = r"E:\jin\netclass"; TMP = os.path.join(APP,"data","export","_g0tmp"); OUT = os.path.join(APP,"data","export")
def sheet(rid, files, out, maxw=420, label=""):
    ims = []
    for f in files:
        fp = os.path.join(TMP, str(rid), f)
        if not os.path.exists(fp): print("  缺", f); continue
        im = Image.open(fp).convert("RGB")
        r = maxw/max(im.width,1)
        im = im.resize((max(1,int(im.width*r)), max(1,int(im.height*r))), Image.LANCZOS)
        ims.append(im)
    if not ims: return
    W = max(i.width for i in ims)+20; H = sum(i.height+12 for i in ims)+12
    cv = Image.new("RGB",(W,H),(250,250,250)); y=6
    for im in ims: cv.paste(im,(10,y)); y+=im.height+12
    cv.save(out); print("  ->", os.path.basename(out), cv.size)
print("1176815 坐标系题:")
sheet(17648, ['g17648b_p2_7.png'], os.path.join(OUT,'_chk1176815.png'))
print("1176818 莱洛三角形:")
sheet(17648, ['g17648b_p2_8.png'], os.path.join(OUT,'_chk1176818.png'))
print("1178482:")
sheet(17786, ['g17786b_p5_18.png'], os.path.join(OUT,'_chk1178482.png'))
print("1178479:")
sheet(17786, ['g17786b_p4_16.png'], os.path.join(OUT,'_chk1178479.png'))
