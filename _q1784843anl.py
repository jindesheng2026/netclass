# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
from PIL import Image, ImageDraw, ImageFont

md = r'E:\jin\netclass\data\media\737739'
nums = ['253', '254', '255', '256', '257', '258', '259', '260']
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 20)
cells = []
for n in nums:
    f = os.path.join(md, 'p737739_%s.png' % n)
    im = Image.open(f).convert('RGB')
    print(n, im.size)
    h = 100
    w = int(im.width * h / im.height)
    if w > 1150:
        w = 1150
        h = int(im.height * w / im.width)
    cells.append((n, im.resize((w, max(h, 36)), Image.LANCZOS)))

rows = []
cur = []
curw = 0
for lb, im in cells:
    if curw + im.width + 110 > 1180 and cur:
        rows.append(cur)
        cur = []
        curw = 0
    cur.append((lb, im))
    curw += im.width + 110
if cur:
    rows.append(cur)

Ht = sum(max(c[1].height for c in r) + 26 for r in rows) + 8
canvas = Image.new('RGB', (1180, Ht), 'white')
d = ImageDraw.Draw(canvas)
y = 6
for r in rows:
    x = 6
    for lb, im in r:
        d.text((x, y + 30), lb, font=font, fill='red')
        canvas.paste(im, (x + 46, y))
        x += im.width + 110
    y += max(c[1].height for c in r) + 26
canvas.save(r'E:\jin\netclass\data\export\q1784843_anl_20261214.png')
print('saved', canvas.size)
