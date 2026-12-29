# -*- coding: utf-8 -*-
"""orig_unverified 诊断：渲染 4 条样本的原卷题块，目视核对「题面到底对不对得上」。"""
import os, sys, sqlite3, json

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import review_kit as RK
from PIL import Image, ImageDraw

SAMPLES = [
    (732806, 1876637, u'A 汉字27 cov0.23 题号2'),
    (53658, 2098482, u'B 汉字2 cov0.00 题号None'),
    (732819, 1877309, u'C 含图 汉字51 cov0.08 题号4'),
    (732806, 1876652, u'D 汉字39 cov0.19 题号17'),
]
OUT = os.path.join(ROOT, 'data', 'export', u'原卷对不上_诊断_20261212.png')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
c.row_factory = sqlite3.Row
imgs = []
for rid, qid, tag in SAMPLES:
    q = c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone()
    q = dict(q) if q else None
    if not q:
        print('缺题', qid); continue
    try:
        p = RK.render_crop(rid, q, dpi=150)
    except Exception as e:
        print('渲染失败', qid, str(e)[:70]); continue
    print(tag, '->', p)
    if not p:
        print('无裁剪（题号定位失败）', qid); continue
    if not os.path.isabs(p):
        p = os.path.join(RK.CACHE, p)
    imgs.append((Image.open(p).convert('RGB'), tag))
W = 1700
pads = []
for im, tag in imgs:
    if im.width > W - 20:
        im = im.resize((W - 20, int(im.height * (W - 20) / im.width)))
    pads.append((im, tag))
rows = (len(pads) + 1) // 2
gap = 14
rowh = [max(pads[i][0].height for i in range(r * 2, min(r * 2 + 2, len(pads)))) for r in range(rows)]
H = sum(rowh) + gap * (rows + 1) + 120
canvas = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(canvas)
d.text((12, 10), u'orig_unverified 诊断：库内题干 vs 原卷裁块（4 条样本）', fill='black')
y = 40
idx = 0
for r in range(rows):
    x = gap
    for col in range(2):
        if idx >= len(pads):
            break
        im, tag = pads[idx]
        canvas.paste(im, (x, y + 24))
        d.text((x, y + 4), tag, fill=(150, 30, 30))
        x += W // 2
        idx += 1
    y += rowh[r] + gap + 24
canvas.save(OUT)
print('拼图 ->', OUT, canvas.size)
