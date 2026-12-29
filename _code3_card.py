# -*- coding: utf-8 -*-
"""把行内小图拼成一张联系表，便于目视"""
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import db
from PIL import Image, ImageDraw, ImageFont

OUT = r'E:\jin\netclass\data\export'
GROUPS = [
    (26863, ['p26863_033.png', 'p26863_034.png', 'p26863_035.png', 'p26863_036.png',
             'p26863_037.png', 'p26863_038.png', 'p26863_039.png'], 'c1285118'),
    (25005, ['p25005_300.png', 'p25005_301.png', 'p25005_302.png'], 'c1271458'),
    (27696, ['p27696_058.png', 'p27696_059.png', 'p27696_060.png', 'p27696_061.png',
             'p27696_062.png', 'p27696_063.png', 'p27696_064.png', 'p27696_065.png',
             'p27696_066.png', 'p27696_067.png', 'p27696_068.png', 'p27696_069.png',
             'p27696_070.png'], 'c1293412'),
]
F = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 22)

for rid, fns, tag in GROUPS:
    imgs = []
    for fn in fns:
        p = os.path.join(r'E:\jin\netclass\data\media', str(rid), fn)
        if not os.path.isfile(p):
            continue
        im = Image.open(p).convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg.convert('RGB')
        # 统一缩放到高不超过 260
        h = im.size[1]
        if h > 260:
            w2 = int(im.size[0] * 260 / h)
            im = im.resize((w2, 260), Image.LANCZOS)
        imgs.append((fn, im))

    cols = 2
    cell_w = 980
    cell_h = 320
    rows = (len(imgs) + cols - 1) // cols
    canvas = Image.new('RGB', (cols * cell_w + 20, rows * cell_h + 20), (245, 246, 248))
    d = ImageDraw.Draw(canvas)
    for i, (fn, im) in enumerate(imgs):
        r, cc = divmod(i, cols)
        x = 20 + cc * cell_w
        y = 20 + r * cell_h
        d.text((x, y), fn, fill=(60, 60, 60), font=F)
        d.rectangle([x - 4, y + 30, x + im.size[0] + 4, y + 34 + im.size[1]], outline=(200, 200, 200))
        canvas.paste(im, (x, y + 34))
        d.text((x + im.size[0] + 10, y + 34), '%dx%d' % im.size, fill=(150, 150, 150), font=F)
    fn = os.path.join(OUT, '%s_图卡_20261214.png' % tag)
    canvas.save(fn)
    print('→', fn, canvas.size)
