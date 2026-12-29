# -*- coding: utf-8 -*-
"""命中抽样目视：原卷裁块网格"""
import os, sys, csv, sqlite3, random
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK

F = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 15)
FB = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
OUT = os.path.join(BASE, "data", "export", "符号在位命中_目视12_20261212.png")
CSV = os.path.join(BASE, "data", "export", "公式符号在位_命中台账_20261212.csv")
CELL_W, PAD = 430, 14

conn = sqlite3.connect(os.path.join(BASE, "data", "app.db"))
conn.execute('PRAGMA busy_timeout=300000')
rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
random.seed(3)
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
    if img and img.height > 220:
        img = img.crop((0, 0, img.width, 220))
    stem = (q[3] or u'').replace(u'\n', u' ')[:44]
    cells.append((rid, qid, stem, img))

ih = max((c[3].height if c[3] else 60) for c in cells)
CH = ih + 62
rows_n = 3
W = CELL_W * 4
H = CH * rows_n + 10
cv = Image.new("RGB", (W, H), (255, 255, 255))
dr = ImageDraw.Draw(cv)
for i, (rid, qid, stem, img) in enumerate(cells):
    cx = (i % 4) * CELL_W
    cy = (i // 4) * CH
    dr.rectangle([cx + 4, cy + 4, cx + CELL_W - 4, cy + CH - 4], outline=(210, 210, 210))
    dr.text((cx + 10, cy + 8), u"#%d  卷%d" % (qid, rid), font=FB, fill=(20, 60, 140))
    dr.text((cx + 10, cy + 30), stem, font=F, fill=(120, 120, 120))
    if img:
        cv.paste(img, (cx + 10, cy + 52))
    else:
        dr.text((cx + 10, cy + 60), u"（裁块缺失）", font=F, fill=(200, 60, 60))
cv.save(OUT)
print(OUT, cv.size, [c[1] for c in cells])
