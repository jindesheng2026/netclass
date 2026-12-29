# -*- coding: utf-8 -*-
import csv, os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
rows = [r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\图片体检_小样30卷_20261205.csv", encoding="utf-8-sig")) if r["问题"] in ("过小","极低信息","模糊")]
rows = rows[:9]
cols, cw, ch = 3, 380, 180
rw = max(1, (len(rows)+cols-1)//cols)
canvas = Image.new("RGB", (cols*cw, rw*(ch+24)), (245,245,245)); dr = ImageDraw.Draw(canvas)
for i, r in enumerate(rows):
    try: im = Image.open(r["路径"]).convert("RGB")
    except: continue
    im.thumbnail((cw-12, ch-12))
    x, y = (i%cols)*cw, (i//cols)*(ch+24)
    dr.rectangle([x+2,y+2,x+cw-2,y+ch+20], outline=(200,200,200))
    canvas.paste(im, (x+6, y+22)); dr.text((x+6, y+5), ("%s %s" % (r["问题"], r["详情"]))[:46], fill="black")
canvas.save(r"E:\jin\netclass\data\export\_imgtest_small.png")
print("->", r"E:\jin\netclass\data\export\_imgtest_small.png", len(rows))
