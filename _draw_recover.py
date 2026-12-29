# -*- coding: utf-8 -*-
"""画改前/改后两版行带，并在每行左边标注它被归到的题号。"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import re
import pdfplumber
from PIL import Image, ImageDraw
import review_kit as RK
import textkit
from _rows_recover_dry import lines_of, recover

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')
rid = int(sys.argv[1]); pno = int(sys.argv[2])

def annotate(ls):
    srt = sorted(ls, key=lambda x: (x['col'], x['top']))
    cur = None
    res = []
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
    base = page.to_image(resolution=120).original.convert('RGB')
    W, H = base.width, base.height
    sc = W / float(page.width)
    panels = []
    for ls, title in ((ls0, u'改前'), (ls1, u'改后（吸附 %d 处，改归属 %d 处）' % (rec, chg))):
        im = base.copy()
        d = ImageDraw.Draw(im)
        for r, q in annotate(ls):
            y0, y1 = int(r['top'] * sc), int(r['bottom'] * sc)
            d.line([(40, y0), (W, y0)], fill=(150, 190, 235), width=1)
            frag = (not HAN.search((r['text'] or '').strip())) and len((r['text'] or '').strip()) <= 14
            if frag:
                d.rectangle([40, y0, W - 2, max(y0 + 3, y1)], outline=(200, 60, 60), width=2)
            lab = q or u'-'
            d.rectangle([0, y0, 34, min(y0 + 16, H)], fill=(30, 80, 160))
            d.text((4, y0 + 2), lab, fill=(255, 255, 255))
        d.rectangle([0, 0, W - 1, 26], fill=(255, 255, 255))
        d.text((8, 6), u'卷%d 第%d页  %s' % (rid, pno, title), fill=(20, 20, 20))
        panels.append(im)
    gap = 16
    out = Image.new('RGB', (W * 2 + gap, H + 30), (245, 247, 250))
    out.paste(panels[0], (0, 30))
    out.paste(panels[1], (W + gap, 30))
    d = ImageDraw.Draw(out)
    d.text((8, 8), u'左：改前（分子行被上一题吃掉）   右：改后（吸附回本题；左侧蓝块=该行被归到的题号）', fill=(30, 30, 30))
    p = r'E:\jin\netclass\data\export\行切块吸附_736586_p2_20261212.png'
    out.save(p, quality=88)
    print('saved', p, out.size, 'rec', rec, 'chg', chg)
