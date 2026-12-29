# -*- coding: utf-8 -*-
"""裁剪放大：只画某一纵向区间，改前/改后并排，标签写归属题号。"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
from PIL import Image, ImageDraw, ImageFont
import review_kit as RK
import textkit
from _rows_recover_dry import lines_of, recover

QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')
rid = int(sys.argv[1]); pno = int(sys.argv[2])
y0 = float(sys.argv[3]); y1 = float(sys.argv[4])

def annotate(ls):
    srt = sorted(ls, key=lambda x: (x['col'], x['top']))
    cur = None; res = []
    for r in srt:
        m = QNO.match((r['text'] or '').strip())
        if m:
            cur = m.group(1)
        res.append((r, cur))
    return res

pdf = RK.to_pdf(rid)
with pdfplumber.open(pdf) as doc:
    page = doc.pages[pno - 1]
    g = textkit._gutter_x(page, min_words=20)
    ls0 = lines_of(page, g)
    ls1, rec, chg = recover(ls0)
    base = page.to_image(resolution=170).original.convert('RGB')
    sc = base.width / float(page.width)
    box = (0, int(y0 * sc), int(430 * sc), int(y1 * sc))
    panels = []
    for ls, title in ((ls0, u'改前'), (ls1, u'改后')):
        im = base.crop(box).copy()
        d = ImageDraw.Draw(im)
        for r, q in annotate(ls):
            yy0 = int(r['top'] * sc) - box[1]
            yy1 = int(r['bottom'] * sc) - box[1]
            if yy1 < 0 or yy0 > im.height:
                continue
            d.line([(46, yy0), (im.width, yy0)], fill=(150, 190, 235), width=1)
            d.rectangle([0, max(0, yy0), 44, max(6, min(im.height, yy0 + 26))], fill=(30, 80, 160))
            d.text((6, max(0, yy0) + 4), u'题%s' % (q or u'-'), fill=(255, 255, 255))
            if not re.search(u'[\u4e00-\u9fff]', (r['text'] or '').strip()) and len((r['text'] or '').strip()) <= 14:
                d.rectangle([46, yy0, im.width - 2, max(yy0 + 3, yy1)], outline=(210, 60, 60), width=2)
        panels.append(im)
    out = Image.new('RGB', (panels[0].width * 2 + 20, panels[0].height + 40), (245, 247, 250))
    out.paste(panels[0], (0, 40)); out.paste(panels[1], (panels[0].width + 20, 40))
    d = ImageDraw.Draw(out)
    d.text((8, 8), u'卷%d 第%d页  左=改前  右=改后   左侧蓝块=该行被切到哪道题   红框=分式碎片行' % (rid, pno), fill=(30, 30, 30))
    d.text((8, 24), u'改前：3+y 被归到上一题；改后：3+y、y-6 都在第 6 题', fill=(160, 40, 40))
    p = r'E:\jin\netclass\data\export\行切块吸附_736586_q6_放大_20261212.png'
    out.save(p, quality=90)
    print('saved', p, out.size)

