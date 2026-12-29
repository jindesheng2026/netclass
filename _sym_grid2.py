# -*- coding: utf-8 -*-
import sys, re, os, random
sys.path.insert(0, r'E:\jin\netclass')
import db
from PIL import Image, ImageDraw

MED = r'E:\jin\netclass\data\media'
IMG = re.compile(r'【IMG:([^】]+)】')
NUM = re.compile(r'^p(\d+)_\d+\.(png|jpg|gif)$', re.I)

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows = c.execute("select resource_id,stem from questions where pickable=1 and stem like '%【IMG:%'").fetchall()

names = {}
for rid, st in rows:
    for n in IMG.findall(st or ''):
        m = NUM.match(n)
        if m and n not in names:
            names[n] = int(m.group(1))

big = []
dots = 0
for n, rid in names.items():
    p = os.path.join(MED, str(rid), n)
    try:
        with Image.open(p) as im:
            w, h = im.size
    except Exception:
        continue
    if w <= 60 and h <= 45 and 0.3 <= (w / max(1, h)) <= 3.5:
        if w >= 8 and h >= 8:
            big.append((n, w, h, rid))
        else:
            dots += 1

print('小图(>=8px)', len(big), '碎点(<8px)', dots)

random.seed(11)
smp = random.sample(big, min(72, len(big)))
CW, CH, COLS = 200, 150, 6
ROWS = (len(smp) + COLS - 1) // COLS
canvas = Image.new('RGB', (CW * COLS, CH * ROWS), 'white')
d = ImageDraw.Draw(canvas)

for i, (n, w, h, rid) in enumerate(smp):
    x = (i % COLS) * CW
    y = (i // COLS) * CH
    try:
        im2 = Image.open(os.path.join(MED, str(rid), n)).convert('RGB')
        sc = min(1.0, (CW - 20) / max(1, w), (CH - 40) / max(1, h))
        nw = max(1, int(w * sc))
        nh = max(1, int(h * sc))
        im2 = im2.resize((nw, nh))
        canvas.paste(im2, (x + 10, y + 8))
    except Exception:
        pass
    d.rectangle([x, y, x + CW - 1, y + CH - 1], outline='#ddd')
    lab = '%s %dx%d' % (n.split('_')[-1].replace('.png', ''), w, h)
    d.text((x + 10, y + CH - 26), lab, fill='#666')

p2 = r'data\export\符号图_目视72_20261213.png'
canvas.save(p2)
print('拼图', p2)
