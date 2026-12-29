# -*- coding: utf-8 -*-
import os
from PIL import Image, ImageDraw, ImageFont

MED = r'E:\jin\netclass\data\media\743116'
OUT = r'E:\jin\netclass\data\export'
FONT = r'C:\Windows\Fonts\msyh.ttc'


def sheet(names, out, cols=4, maxw=1500, pad=10, label_h=28):
    ims = [(n, Image.open(os.path.join(MED, n)).convert('RGB')) for n in names]
    rows = (len(ims) + cols - 1) // cols
    cellw = (maxw - pad * 2 * cols) / float(cols)
    # 每张等比缩到 cellw 内
    scaled = []
    for n, im in ims:
        k = min(1.0, cellw / float(im.width))
        scaled.append((n, im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)))
    cellh = max(im.height for _, im in scaled) + label_h + pad * 2
    W = int(cellw + pad * 2) * cols
    H = int(cellh) * rows
    canvas = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FONT, 22)
    for i, (n, im) in enumerate(scaled):
        r, c = divmod(i, cols)
        x0 = int((cellw + pad * 2) * c)
        y0 = int(cellh * r)
        d.text((x0 + 6, y0 + 4), n.replace('p743116_', '').replace('.png', ''), fill='black', font=f)
        canvas.paste(im, (x0 + pad, y0 + label_h))
        d.rectangle([x0, y0, x0 + int(cellw + pad * 2) - 1, y0 + int(cellh) - 1], outline=(190, 190, 190))
    canvas.save(out)
    print('saved', out, canvas.size)


sheet(['p743116_%03d.png' % i for i in range(68, 72)], os.path.join(OUT, 'q2122268_opt_20261214.png'), cols=4, maxw=1500)
sheet(['p743116_%03d.png' % i for i in range(72, 80)], os.path.join(OUT, 'q2122268_anl1_20261214.png'), cols=2, maxw=1400)
sheet(['p743116_%03d.png' % i for i in range(80, 88)], os.path.join(OUT, 'q2122268_anl2_20261214.png'), cols=2, maxw=1400)
