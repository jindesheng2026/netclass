# -*- coding: utf-8 -*-
"""跨页串图候选全量目视：分批网格，每张 20 格（4列5行），覆盖全部候选"""
import os, sys, csv, sqlite3, random
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK

F = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FB = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)
SRC = os.path.join(BASE, "data", "export", "跨页串图清单_20261212.csv")
OUTDIR = os.path.join(BASE, "data", "export")
CELL_W, PAD, PER = 430, 12, 20
COLS = 4

conn = sqlite3.connect(os.path.join(BASE, "data", "app.db"))
conn.execute('PRAGMA busy_timeout=300000')
rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
rows = [r for r in rows if (r.get('qid') or '').strip()]
print('候选', len(rows))
dealt = {'1881520', '1896387', '2185747'}
print('已摘3条仍在清单:', [r['qid'] for r in rows if r['qid'] in dealt])

random.seed(11)
rows.sort(key=lambda r: int(r['qid']))
batch = []
imgs_meta = []
for r in rows:
    rid, qid = int(r['rid']), int(r['qid'])
    q = conn.execute('select id,resource_id,seq,stem,options,answer,images from questions where id=?', (qid,)).fetchone()
    if not q:
        continue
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
    if img and img.height > 240:
        img = img.crop((0, 0, img.width, 240))
    batch.append((rid, qid, r['seq'], r['上题seq'], r['串进来的图'], (q[3] or u''), img))
    if len(batch) == PER:
        imgs_meta.append(batch); batch = []
if batch:
    imgs_meta.append(batch)

n = 0
for bi, cells in enumerate(imgs_meta, 1):
    ih = max((c[6].height if c[6] else 60) for c in cells)
    CH = ih + 78
    rows_n = (len(cells) + COLS - 1) // COLS
    W = CELL_W * COLS
    cv = Image.new("RGB", (W, CH * rows_n + 10), (255, 255, 255))
    dr = ImageDraw.Draw(cv)
    for i, (rid, qid, seq, pseq, f, stem, img) in enumerate(cells):
        cx = (i % COLS) * CELL_W
        cy = (i // COLS) * CH
        dr.rectangle([cx + 4, cy + 4, cx + CELL_W - 4, cy + CH - 4], outline=(210, 210, 210))
        dr.text((cx + 10, cy + 8), u"#%d 卷%d s%s←s%s" % (qid, rid, seq, pseq), font=FB, fill=(20, 60, 140))
        dr.text((cx + 10, cy + 27), u"串入:" + f, font=F, fill=(180, 60, 60))
        dr.text((cx + 10, cy + 45), (u' '.join((stem or '').split()))[:54], font=F, fill=(120, 120, 120))
        if img:
            cv.paste(img, (cx + 10, cy + 66))
        else:
            dr.text((cx + 10, cy + 72), u"（裁块缺失）", font=F, fill=(200, 60, 60))
    out = os.path.join(OUTDIR, "跨页串图_全量目视_第%d张.png" % bi)
    cv.save(out)
    print(out, cv.size, '格数', len(cells))
    n += len(cells)
print('共格', n)
