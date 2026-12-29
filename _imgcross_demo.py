# -*- coding: utf-8 -*-
"""跨页串图候选：本题原卷题块目视（12 格），看该图是否真的画在本题里"""
import os, sys, csv, sqlite3, random
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK

F = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FB = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)
SRC = os.path.join(BASE, "data", "export", "跨页串图清单_20261212.csv")
OUT = os.path.join(BASE, "data", "export", "跨页串图_目视12_20261212.png")
CELL_W, PAD = 430, 12

conn = sqlite3.connect(os.path.join(BASE, "data", "app.db"))
conn.execute('PRAGMA busy_timeout=300000')
rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
random.seed(5)
pick = random.sample(rows, 12)

cells = []
for r in pick:
    rid, qid = int(r['rid']), int(r['qid'])
    q = conn.execute('select id,resource_id,seq,stem,options,answer,images from questions where id=?', (qid,)).fetchone()
    d = dict(id=q[0], resource_id=q[1], seq=q[2], stem=q[3], options=q[4], answer=q[5], images=q[6])
    fn = RK.render_crop(rid, d)
    img = None
    if fn:
        p = os.path.join(RK.CACHE, fn)
        if os.path.exists(p):
            img = Image.open(p).convert("RGB")
    if img and img.width > CELL_W - PAD * 2:
        w2 = CELL_W - PAD * 2
        img = img.resize((w2, int(img.height * w2 / img.width)), Image.LANCZOS)
    if img and img.height > 250:
        img = img.crop((0, 0, img.width, 250))
    cells.append((rid, qid, r['seq'], r['上题seq'], r['串进来的图'], (q[3] or u''), img))

ih = max((c[6].height if c[6] else 60) for c in cells)
CH = ih + 76
W = CELL_W * 4
cv = Image.new("RGB", (W, CH * 3 + 10), (255, 255, 255))
dr = ImageDraw.Draw(cv)
for i, (rid, qid, seq, pseq, f, stem, img) in enumerate(cells):
    cx = (i % 4) * CELL_W
    cy = (i // 4) * CH
    dr.rectangle([cx + 4, cy + 4, cx + CELL_W - 4, cy + CH - 4], outline=(210, 210, 210))
    dr.text((cx + 10, cy + 8), u"#%d 卷%d seq%s(上题%s)" % (qid, rid, seq, pseq), font=FB, fill=(20, 60, 140))
    dr.text((cx + 10, cy + 27), u"串入:" + f, font=F, fill=(180, 60, 60))
    dr.text((cx + 10, cy + 45), (u' '.join(stem.split()))[:52], font=F, fill=(120, 120, 120))
    if img:
        cv.paste(img, (cx + 10, cy + 64))
    else:
        dr.text((cx + 10, cy + 70), u"（裁块缺失）", font=F, fill=(200, 60, 60))
cv.save(OUT)
print(OUT, cv.size)
