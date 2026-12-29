"""顺移候选联系表：题干 ▯ 候选图，逐条看。"""
import json, os, sqlite3, sys
from PIL import Image, ImageDraw, ImageFont

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
c = sqlite3.connect(DB)
d = json.load(open(r"E:\jin\netclass\data\_shift_left.json", encoding="utf-8"))
a, b = int(sys.argv[1]), int(sys.argv[2])
sel = d[a:b]

F = r"C:\Windows\Fonts\simhei.ttf"
f1 = ImageFont.truetype(F, 15)
f2 = ImageFont.truetype(F, 13)
ROW, W = 150, 1100
img = Image.new("RGB", (W, ROW * len(sel)), "white")
dr = ImageDraw.Draw(img)

for i, x in enumerate(sel):
    qid, aid, rid, seq, png, stem = x[0], x[1], x[2], x[3], x[4], x[5]
    y = i * ROW
    dr.text((8, y + 4), "#%s  A=#%s  %s" % (qid, aid, png), font=f2, fill=(150, 0, 0))
    t = (stem or "").replace("\n", " / ")
    # 换行
    line, ly = "", y + 24
    for ch in t:
        if dr.textlength(line + ch, font=f1) > 760:
            dr.text((8, ly), line, font=f1, fill="black"); line = ch; ly += 19
            if ly > y + ROW - 20:
                break
        else:
            line += ch
    if line and ly <= y + ROW - 20:
        dr.text((8, ly), line, font=f1, fill="black")
    p = os.path.join(MEDIA, str(rid), png)
    try:
        im = Image.open(p).convert("RGB")
        im.thumbnail((300, ROW - 16))
        img.paste(im, (780, y + 8))
    except Exception as e:
        dr.text((780, y + 40), "缺图", font=f2, fill=(200, 0, 0))
    dr.line([(0, y + ROW - 1), (W, y + ROW - 1)], fill=(220, 220, 220))

out = r"E:\jin\netclass\data\export\_shift_%d_%d.png" % (a, b)
img.save(out)
print(out, len(sel))
