# -*- coding: utf-8 -*-
"""画 737982 第5页的行切块：渲染页面 + 每行水平带 + 碎片行红框。"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
from PIL import ImageDraw
import review_kit as RK
import textkit
import re

HAN = re.compile(u'[\u4e00-\u9fff]')
rid, pno = 737982, 5
pdf = RK.to_pdf(rid)
with pdfplumber.open(pdf) as doc:
    page = doc.pages[pno - 1]
    im = page.to_image(resolution=150).original.convert('RGB')
    sc = im.width / float(page.width)
    rows, g = textkit._page_rows(page, False, False)
    d = ImageDraw.Draw(im)
    for i, (t, tp, bt, col) in enumerate(rows):
        w = None
        narrow = (not HAN.search(t)) and len(t) <= 12
        band = int(tp * sc), int(bt * sc)
        d.line([(0, band[0]), (im.width, band[0])], fill=(120, 170, 240), width=1)
        if narrow:
            d.rectangle([0, band[0] - 1, im.width - 1, band[1] + 1], outline=(220, 60, 60), width=2)
        d.text((4, band[0] + 1), str(i), fill=(20, 90, 200))
    d.text((4, im.height - 16), u'蓝线=行边界 红框=无汉字窄行(疑似分式碎片) 行数=%d' % len(rows), fill=(30, 30, 30))
    out = r'E:\jin\netclass\data\export\行切块归因_737982_p5_20261212.png'
    im.save(out, quality=88)
    print('saved', out, im.size, 'rows', len(rows))
