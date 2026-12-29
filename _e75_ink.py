# -*- coding: utf-8 -*-
"""D437 step6: 候选墨迹指标 + 拼样张"""
import os
import sys
import json
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

CLS = r"E:\jin\netclass\data\export\_d437_cls.jsonl"
OUTJ = r"E:\jin\netclass\data\export\_d437_ink.json"
rows = [json.loads(l) for l in open(CLS, encoding='utf-8')]
rows = [r for r in rows if r['kind'] != 'none']


def ink(r):
    p = os.path.join(web.config.MEDIA_DIR, str(r['rid']), r['img'])
    try:
        with Image.open(p) as im:
            a = np.array(im.convert('L'))
    except Exception:
        return (0, 0.0, 0.0)
    dark = (a < 200)
    rowsd = dark.sum(axis=1) > max(1, a.shape[1] * 0.004)
    segs, run = 0, False
    for v in rowsd:
        if v and not run:
            segs += 1
            run = True
        elif not v:
            run = False
    cols = dark.sum(axis=0) > max(1, a.shape[0] * 0.004)
    return (segs, float(rowsd.mean()), float(cols.mean()))


for r in rows:
    r['segs'], r['inkh'], r['inkw'] = ink(r)
json.dump(rows, open(OUTJ, 'w', encoding='utf-8'), ensure_ascii=False)

import collections
g = collections.defaultdict(list)
for r in rows:
    g[(r['kind'], 'small' if (r['disp_w'] or 0) < 240 else 'big')].append(r)
for k, v in sorted(g.items(), key=lambda x: -len(x[1])):
    ih = np.array([x['inkh'] for x in v])
    ar = np.array([x['h'] / float(x['w']) for x in v])
    print(k, len(v),
          'inkh p25/p50/p75=%0.2f/%0.2f/%0.2f' % tuple(np.percentile(ih, [25, 50, 75])),
          'h/w p25/p50/p75=%0.2f/%0.2f/%0.2f' % tuple(np.percentile(ar, [25, 50, 75])),
          'segs<=1:%d' % sum(1 for x in v if x['segs'] <= 1))

random.seed(7)
picks = []
for b in [('fig', 'small'), ('eq', 'small'), ('fig', 'big'), ('eq', 'big'), ('fig', '?')]:
    v = g.get(b, [])
    if v:
        picks += random.sample(v, min(5, len(v)))

W, H = 1180, 1010
sheet = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(sheet)
fp = r"C:\Windows\Fonts\msyh.ttc"
f1 = ImageFont.truetype(fp, 14)
f2 = ImageFont.truetype(fp, 12)
d.rectangle([0, 0, W, 48], fill=(32, 38, 48))
d.text((16, 12), u'D437 候选样张：如图题里 110~340px 的小图（kind / 显示宽 / 墨迹行占比）',
       font=ImageFont.truetype(fp, 19), fill='white')

x0, y0 = 14, 58
cw, ch = 232, 190
imgbox = (198, 128)
for i, r in enumerate(picks):
    cx = x0 + (i % 5) * cw
    cy = y0 + (i // 5) * ch
    p = os.path.join(web.config.MEDIA_DIR, str(r['rid']), r['img'])
    try:
        im = Image.open(p).convert('RGB')
        im.thumbnail(imgbox)
        sheet.paste(im, (cx + (cw - im.width) // 2 - 6, cy + (imgbox[1] - im.height) // 2))
    except Exception:
        d.text((cx, cy + 40), u'读图失败', font=f1, fill=(200, 0, 0))
    d.rectangle([cx - 8, cy - 6, cx + cw - 18, cy + ch - 14], outline=(210, 214, 220))
    cap = u'#%s %s %dx%d' % (r['id'], r['kind'], r['w'], r['h'])
    d.text((cx - 2, cy + imgbox[1] + 6), cap, font=f1, fill=(40, 46, 56))
    d.text((cx - 2, cy + imgbox[1] + 26),
           u'显示%d 墨%.2f %d段' % (r['disp_w'] or 0, r['inkh'], r['segs']), font=f2,
           fill=(120, 126, 136))

sheet.save(r"E:\jin\netclass\data\export\_d437_sheet.png")
print('样张', len(picks))
