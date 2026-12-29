# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

MED = r'E:\jin\netclass\data\media\743116'
OUT = r'E:\jin\netclass\data\export'
FONT = r'C:\Windows\Fonts\msyh.ttc'


def sheet(names, out, cols=4, scale=1.0, pad=8, label_h=26):
    ims = [(n, Image.open(os.path.join(MED, n)).convert('RGB')) for n in names]
    maxh = max(im.height for _, im in ims) * scale
    cellw = max(im.width for _, im in ims) * scale + pad * 2
    cellh = maxh + pad * 2 + label_h
    rows = (len(ims) + cols - 1) // cols
    W = cellw * min(cols, len(ims))
    H = cellh * rows
    canvas = Image.new('RGB', (int(W), int(H)), 'white')
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FONT, 20)
    for i, (n, im) in enumerate(ims):
        r, c = divmod(i, cols)
        x0 = int(c * cellw)
        y0 = int(r * cellh)
        d.text((x0 + 6, y0 + 4), n.replace('p743116_', '').replace('.png', ''), fill='black', font=f)
        im2 = im.resize((int(im.width * scale), int(im.height * scale), ), Image.LANCZOS) if scale != 1 else im
        canvas.paste(im2, (x0 + pad, y0 + label_h + pad))
        d.rectangle([x0, y0, x0 + int(cellw) - 1, y0 + int(cellh) - 1], outline=(200, 200, 200))
    canvas.save(out)
    print('saved', out, canvas.size)


sheet(['p743116_%03d.png' % i for i in range(68, 72)], os.path.join(OUT, 'q2122268_opt_20261214.png'), cols=4, scale=4.0)
sheet(['p743116_%03d.png' % i for i in range(72, 80)], os.path.join(OUT, 'q2122268_anl1_20261214.png'), cols=2, scale=1.6)
sheet(['p743116_%03d.png' % i for i in range(80, 88)], os.path.join(OUT, 'q2122268_anl2_20261214.png'), cols=2, scale=1.6)
