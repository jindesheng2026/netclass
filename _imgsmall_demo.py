# -*- coding: utf-8 -*-
"""图堆题分层精算 + 12 条目视网格（图数/汉字数标注 + 原卷裁块）"""
import os, sys, json, re, random, sqlite3
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
HAN = re.compile(u'[\u4e00-\u9fff]')
def imgs_of(js):
    try:
        v = json.loads(js or '[]')
        return v if isinstance(v, list) else []
    except Exception:
        return []

rows = conn.execute("select q.id,q.resource_id,q.seq,q.stem,q.images,q.options,q.answer,r.path from questions q left join resources r on r.id=q.resource_id where q.pickable=1 and q.images not in ('[]','','null','None')").fetchall()
data = []
for qid, rid, seq, stem, js, opts, ans, path in rows:
    n = len(imgs_of(js)); h = len(HAN.findall(stem or ''))
    if n >= 10 and h < 30:
        data.append((qid, rid, seq, n, h, stem, js, opts, ans, path))
print('候选', len(data), '涉卷', len(set(d[1] for d in data)))
for lo, hi in ((50, 10 ** 9), (30, 49), (20, 29), (15, 19), (10, 14)):
    sub = [d for d in data if lo <= d[3] <= hi]
    print('  图%d-%s : %d 条' % (lo, '∞' if hi > 10 ** 8 else hi, len(sub)))

F = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
FB = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)
CELL_W, COLS = 430, 4
random.seed(21)
pick = random.sample(data, 12)
cells = []
for qid, rid, seq, n, h, stem, js, opts, ans, path in pick:
    d = dict(id=qid, resource_id=rid, seq=seq, stem=stem, options=opts, answer=ans, images=js)
    img = None
    try:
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
    if img and img.height > 240:
        img = img.crop((0, 0, img.width, 240))
    cells.append((qid, rid, seq, n, h, stem, img))
ih = max((c[6].height if c[6] else 60) for c in cells)
CH = ih + 78
cv = Image.new('RGB', (CELL_W * COLS, CH * 3 + 10), (255, 255, 255))
dr = ImageDraw.Draw(cv)
for i, (qid, rid, seq, n, h, stem, img) in enumerate(cells):
    cx = (i % COLS) * CELL_W; cy = (i // COLS) * CH
    dr.rectangle([cx + 4, cy + 4, cx + CELL_W - 4, cy + CH - 4], outline=(210, 210, 210))
    dr.text((cx + 10, cy + 8), u'#%d 卷%d s%s  图%d 汉字%d' % (qid, rid, seq, n, h), font=FB, fill=(20, 60, 140))
    dr.text((cx + 10, cy + 27), u'    ' + (u' '.join((stem or '').split()))[:46], font=F, fill=(120, 120, 120))
    if img:
        cv.paste(img, (cx + 10, cy + 50))
    else:
        dr.text((cx + 10, cy + 55), u'（裁块缺失）', font=F, fill=(200, 60, 60))
out = os.path.join(BASE, 'data', 'export', '图堆题_目视12_20261212.png')
cv.save(out)
print(out, cv.size)
for c in cells:
    print('#%d 卷%d s%s 图%d 汉字%d  %s' % (c[0], c[1], c[2], c[3], c[4], (c[5] or '').replace('\n', ' ')[:60]))
