# -*- coding: utf-8 -*-
import csv, os, collections
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\图片体检_200卷_20261205.csv", encoding="utf-8-sig")))
bys = collections.defaultdict(list)
for r in rows: bys[r["问题"]].append(r)
print("过小 尺寸分布:", collections.Counter("%sx%s" % (r["宽"], r["高"]) for r in bys["过小"]).most_common(10))
print("全白 样例:", [(r["宽"], r["高"], r["字节"]) for r in bys["全白"][:6]])
print("极低信息 样例:", [(r["宽"], r["高"], r["字节"]) for r in bys["极低信息"][:6]])

def grid(items, out, cols=4, cw=300, ch=170):
    items = [r for r in items if os.path.exists(r["路径"])][:12]
    rw = max(1, (len(items)+cols-1)//cols)
    cv = Image.new("RGB", (cols*cw, rw*(ch+26)), (248,248,248)); dr = ImageDraw.Draw(cv)
    for i, r in enumerate(items):
        try: im = Image.open(r["路径"]).convert("RGB")
        except: continue
        im.thumbnail((cw-14, ch-14))
        x, y = (i%cols)*cw, (i//cols)*(ch+26)
        dr.rectangle([x+2,y+2,x+cw-2,y+ch+22], outline=(205,205,205))
        cv.paste(im, (x+7, y+24))
        dr.text((x+7, y+6), ("%s %s %sx%s" % (r["卷id"], r["问题"], r["宽"], r["高"]))[:44], fill="black")
    cv.save(out); print("->", out, len(items))

grid(bys["过小"], r"E:\jin\netclass\data\export\_img200_small.png")
grid(bys["全白"] + bys["极低信息"], r"E:\jin\netclass\data\export\_img200_blank.png")
