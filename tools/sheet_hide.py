import sqlite3, sys, os
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from PIL import Image, ImageDraw, ImageFont

c = sqlite3.connect(r"data/app.db")
items = [(144, 37753, "p37753_012.jpeg"), (760, 44469, "p44469_024.png"),
         (896, 44458, "p44458_061.png"), (1376, 44650, "p44650_016.jpeg"),
         (1411, 44580, "p44580_035.png"), (1467, 44569, "p44569_031.png")]
F = r"C:\Windows\Fonts\simhei.ttf"
f1 = ImageFont.truetype(F, 14)
ROW, W = 210, 980
img = Image.new("RGB", (W, ROW * len(items)), "white")
dr = ImageDraw.Draw(img)
for i, (qid, rid, fn) in enumerate(items):
    s = c.execute("select stem from questions where id=?", (qid,)).fetchone()[0] or ""
    y = i * ROW
    dr.text((8, y + 4), "#%s %s" % (qid, fn), font=f1, fill=(160, 0, 0))
    t = s.replace("\n", " / ")[:150]
    dr.text((8, y + 26), t, font=f1, fill="black")
    p = os.path.join("data/media", str(rid), fn)
    try:
        im = Image.open(p).convert("RGB"); im.thumbnail((440, ROW - 14))
        img.paste(im, (520, y + 6))
    except Exception as e:
        dr.text((520, y + 60), "读不到", font=f1, fill=(200, 0, 0))
    dr.line([(0, y + ROW - 1), (W, y + ROW - 1)], fill=(210, 210, 210))
img.save(r"data/export/_hide6.png")
print("ok")
