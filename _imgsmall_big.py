# -*- coding: utf-8 -*-
"""① 按 stem 内联 IMG 数重算（比 images 数组更准）② 图>=50 的 581 条抽 8 条目视"""
import os, sys, json, re, random, sqlite3
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
HAN = re.compile(u'[\u4e00-\u9fff]')
IMG = re.compile(u'【IMG:([^】]+)】')
def imgs_of(js):
    try:
        v = json.loads(js or '[]')
        return v if isinstance(v, list) else []
    except Exception:
        return []

rows = conn.execute("select q.id,q.resource_id,q.seq,q.stem,q.images,q.options,q.answer from questions q where q.pickable=1").fetchall()
b = {}
cand_arr, cand_stem = [], []
for qid, rid, seq, stem, js, opts, ans in rows:
    na = len(imgs_of(js))
    ns = len(IMG.findall(stem or ''))
    h = len(HAN.findall(stem or ''))
    b[ns] = b.get(ns, 0) + 1
    if ns >= 10 and h < 30:
        cand_stem.append((qid, rid, seq, ns, na, h, stem, js, opts, ans))
    if na >= 50 and h < 30:
        cand_arr.append((qid, rid, seq, ns, na, h, stem, js, opts, ans))
print('stem 内联 IMG 数分布(前12):', sorted(b.items())[:12])
print('stem内联>=10:', sum(v for k, v in b.items() if k >= 10))
print('stem内联IMG>=10 且 汉字<30:', len(cand_stem), '涉卷', len(set(c[1] for c in cand_stem)))
print('images>=50 且 汉字<30:', len(cand_arr), '涉卷', len(set(c[1] for c in cand_arr)))
print('两者交集:', len(set(c[0] for c in cand_stem) & set(c[0] for c in cand_arr)))

F = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FB = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)
CELL_W, COLS = 430, 4
random.seed(33)
pick = random.sample(cand_arr, 8)
cells = []
for qid, rid, seq, ns, na, h, stem, js, opts, ans in pick:
    img = None
    try:
        d = dict(id=qid, resource_id=rid, seq=seq, stem=stem, options=opts, answer=ans, images=js)
        fn = RK.render_crop(rid, d)
        if fn:
            p = os.path.join(RK.CACHE, fn)
            if os.path.exists(p):
                img = Image.open(p).convert('RGB')
    except Exception:
        pass
    if img and img.width > CELL_W - 24:
        w2 = CELL_W - 24
        img = img.resize((w2, int(img.height * w2 / img.width)), Image.LANCZOS)
    cells.append((qid, rid, seq, ns, na, h, stem, img))
ih = max((c[7].height if c[7] else 60) for c in cells)
CH = ih + 78
cv = Image.new('RGB', (CELL_W * COLS, CH * 2 + 10), (255, 255, 255))
dr = ImageDraw.Draw(cv)
for i, (qid, rid, seq, ns, na, h, stem, img) in enumerate(cells):
    cx = (i % COLS) * CELL_W; cy = (i // COLS) * CH
    dr.rectangle([cx + 4, cy + 4, cx + CELL_W - 4, cy + CH - 4], outline=(210, 210, 210))
    dr.text((cx + 10, cy + 8), u'#%d 卷%d s%s 图数组%d 内联%d 汉字%d' % (qid, rid, seq, na, ns, h), font=FB, fill=(20, 60, 140))
    dr.text((cx + 10, cy + 27), u'    ' + (u' '.join((stem or '').split()))[:46], font=F, fill=(120, 120, 120))
    if img:
        cv.paste(img, (cx + 10, cy + 50))
    else:
        dr.text((cx + 10, cy + 55), u'（裁块缺失）', font=F, fill=(200, 60, 60))
out = os.path.join(BASE, 'data', 'export', '图堆_大图数_目视8_20261212.png')
cv.save(out)
print(out, cv.size)
