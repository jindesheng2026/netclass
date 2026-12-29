# -*- coding: utf-8 -*-
"""v4 vs v5（分式-根号耦合）4 格对照图"""
import os, sys, csv, sqlite3
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK

F = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 13)
FB = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
rows = {r['seq'] + '@' + r['rid']: r for r in
        csv.DictReader(open(os.path.join(BASE, 'data', 'export', '根号重建v5_分式耦合_dry_20261212.csv'), encoding='utf-8-sig'))}

PICK = [('14@737982', u'分式被开方数 · v5 修好'),
        ('11@737941', u'分式被开方数 · v5 修好'),
        ('8@737941', u'根号丢失 · v5 未复原'),
        ('43@737982', u'行切块错位 · 两版都不行')]

CELL_W, PAD = 830, 12
cells = []
for key, tag in PICK:
    r = rows.get(key)
    if not r:
        continue
    q = conn.execute('select id,resource_id,seq,stem,options,answer,images from questions where id=?', (int(r['qid']),)).fetchone()
    d = dict(id=q[0], resource_id=q[1], seq=q[2], stem=q[3], options=q[4], answer=q[5], images=q[6])
    fn = RK.render_crop(int(r['rid']), d)
    img = None
    if fn and os.path.exists(os.path.join(RK.CACHE, fn)):
        img = Image.open(os.path.join(RK.CACHE, fn)).convert('RGB')
    if img and img.width > CELL_W - PAD * 2:
        w2 = CELL_W - PAD * 2
        img = img.resize((w2, int(img.height * w2 / img.width)), Image.LANCZOS)
    if img and img.height > 230:
        img = img.crop((0, 0, img.width, 230))
    cells.append((tag, r, img))

ih = max((c[2].height if c[2] else 60) for c in cells)
CH = ih + 132
cv = Image.new("RGB", (CELL_W * 2, CH * 2 + 10), (255, 255, 255))
dr = ImageDraw.Draw(cv)
for i, (tag, r, img) in enumerate(cells):
    cx = (i % 2) * CELL_W; cy = (i // 2) * CH
    dr.rectangle([cx + 4, cy + 4, cx + CELL_W - 4, cy + CH - 4], outline=(205, 205, 205))
    dr.text((cx + 10, cy + 8), u'%s  #%s 卷%s s%s' % (tag, r['qid'], r['rid'], r['seq']), font=FB, fill=(20, 60, 140))
    dr.text((cx + 10, cy + 28), u'v4: ' + (u' '.join(r['v4重建'].split())[:104] or u'（无）'), font=F, fill=(130, 130, 130))
    dr.text((cx + 10, cy + 46), u'v5: ' + (u' '.join(r['v5重建'].split())[:104] or u'（无）'), font=F, fill=(180, 60, 60))
    if img:
        cv.paste(img, (cx + 10, cy + 66))
out = os.path.join(BASE, 'data', 'export', '根号分式耦合_v4v5对照_20261212.png')
cv.save(out)
print(out, cv.size)
