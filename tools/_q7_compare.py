# -*- coding: utf-8 -*-
"""生成裁前/裁后对比图（抽样，每张 3 组）。"""
import os, json, sqlite3, random
os.chdir(r"E:\jin\netclass")
from PIL import Image, ImageDraw, ImageFont

BK = r"data\backup\q7_20261208_130846"
data = json.load(open(BK + "_stem.json", encoding="utf-8"))
A = data["A"]
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 20)
W = 700
PAD, LAB = 12, 30


def load(p):
    im = Image.open(p).convert("RGB")
    if im.width > W:
        im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    return im


random.seed(11)
sel = [x for x in A if x["h"] > 400]
samp = random.sample(sel, min(9, len(sel)))

panels = []
for x in samp:
    rid, fn = x["rid"], x["fn"]
    old = os.path.join(BK, "%s__%s" % (rid, fn))
    cur = os.path.join(r"data\media", str(rid), fn)
    if os.path.exists(old) and os.path.exists(cur):
        panels.append((x, load(old), load(cur)))


def make(part, path):
    hs = [p[1].height + p[2].height + LAB * 2 + PAD * 3 for p in part]
    cv = Image.new("RGB", (W + PAD * 2, sum(hs)), "white")
    d = ImageDraw.Draw(cv)
    y = 0
    for (x, im1, im2), _ in zip(part, hs):
        d.text((PAD, y + 4), "原图 %dx%d   #%d" % (x["w"], x["h"], x["qid"]), "black", FONT)
        y += LAB
        cv.paste(im1, (PAD, y)); y += im1.height + PAD
        d.line([(PAD, y - PAD // 2), (W + PAD, y - PAD // 2)], fill=(190, 190, 190), width=2)
        d.text((PAD, y + 2), "裁后 %dx%d（切 y=%d 答案带）" % (x["w"], x["cut"], x["cut"]),
               fill=(180, 30, 30), font=FONT)
        y += LAB
        cv.paste(im2, (PAD, y)); y += im2.height + PAD * 2
    cv.save(path)
    print("已生成", path, cv.size)


n = 0
for i in range(0, len(panels), 3):
    n += 1
    make(panels[i:i + 3], r"data\export\对比_裁前裁后_%d.png" % n)
c.close()
