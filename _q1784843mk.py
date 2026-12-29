# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
from PIL import Image, ImageDraw, ImageFont

md = r'E:\jin\netclass\data\media\737739'
nums = ['052', '053', '054', '055', '056', '057', '058', '059', '060']
labels = [u'052', u'053', u'054', u'055', u'056', u'A', u'B', u'C', u'D']
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 22)
cells = []
for n, lb in zip(nums, labels):
    f = os.path.join(md, 'p737739_%s.png' % n)
    if not os.path.exists(f):
        print('缺', f)
        continue
    im = Image.open(f).convert('RGB')
    print(n, lb, im.size)
    cells.append((lb, im))

# 统一缩放高度到 90，但小图放大到 90
for lb, im in cells:
    print(lb, im.size)
W = 1200
rows = []
row_h = []
cur = []
curw = 0
for lb, im in cells:
    h = 90
    w = int(im.width * h / im.height)
    if w > 1100:
        w = 1100
        h = int(im.height * w / im.width)
    cur.append((lb, im.resize((w, max(h, 40)), Image.LANCZOS)))
    curw += w + 90
    if curw > 1100:
        rows.append(cur)
        row_h.append(max(c[1].height for c in cur))
        cur = []
        curw = 0
if cur:
    rows.append(cur)
    row_h.append(max(c[1].height for c in cur))

Wt = 1200
Ht = sum(h + 20 for h in row_h) + 20
canvas = Image.new('RGB', (Wt, Ht), 'white')
d = ImageDraw.Draw(canvas)
y = 10
for r, h in zip(rows, row_h):
    x = 10
    for lb, im in r:
        d.text((x, y + 20), lb, font=font, fill='black')
        canvas.paste(im, (x + 50, y))
        x += im.width + 90
    y += h + 20
canvas.save(r'E:\jin\netclass\data\export\q1784843_formulas_20261214.png')
print('saved', Wt, Ht)
