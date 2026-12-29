# -*- coding: utf-8 -*-
"""原卷 vs OCR 对照图：左为原页渲染，右为该页 OCR 逐行文本"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocr_page
from PIL import Image, ImageDraw, ImageFont

ROOT = r'E:\jin\netclass'
FONT = r'C:\Windows\Fonts\msyh.ttc'
OUT = os.path.join(ROOT, 'data', 'export', 'ocr试点')


def build(path, page, out_png, zoom=1.8, width_img=640, width_txt=880):
    cache = {}
    for line in open(os.path.join(ROOT, 'data', '_ocrpage_cache.jsonl'), encoding='utf-8'):
        d = json.loads(line)
        if isinstance(d.get('items'), list):
            cache[d['k']] = d
    keys = [k for k in cache if k.split('|')[1] == path and k.endswith('|p%d' % page)]
    if keys:
        items = cache[keys[-1]]['items']
        lines, gutter = ocr_page.lines_from_items(items)
    else:
        png = ocr_page.render_page(path, page, zoom)
        lines, items, gutter = ocr_page.page_lines(png)
    png = ocr_page.render_page(path, page, zoom)
    im = Image.open(png).convert('RGB')
    ratio = width_img / im.width
    im = im.resize((width_img, int(im.height * ratio)), Image.LANCZOS)

    font = ImageFont.truetype(FONT, 17)
    lh = 24
    txt_h = max(im.height, lh * (len(lines) + 6))
    canvas = Image.new('RGB', (width_img + width_txt + 30, max(im.height, txt_h) + 20), 'white')
    canvas.paste(im, (10, 10))
    d = ImageDraw.Draw(canvas)
    y = 10
    d.text((width_img + 24, y), 'OCR 逐行（左栏 c0 / 右栏 c1，置信度）', font=ImageFont.truetype(FONT, 18), fill=(180, 60, 40))
    y += 28
    for l in lines:
        tag = 'c%d %.2f ' % (l.get('col', 0), l['conf'])
        s = tag + l['text']
        while len(s) > 0:
            d.text((width_img + 24, y), s[:52], font=font, fill=(30, 30, 30))
            s = s[52:]
            y += lh
            if y > canvas.height - lh:
                break
        if y > canvas.height - lh:
            break
    canvas.save(out_png)
    print('→', out_png, canvas.size, '行', len(lines), 'gutter', gutter)


if __name__ == '__main__':
    d = json.load(open(os.path.join(ROOT, 'data', 'export', 'ocr试点_30卷名单.json'), encoding='utf-8'))
    byid = {x['id']: x for x in d}
    jobs = [(2757, 1), (2757, 2), (1569, 2), (1618, 0)]
    for rid, pg in jobs:
        r = byid.get(rid)
        build(r['path'], pg, os.path.join(OUT, '对照_卷%d_p%d.png' % (rid, pg + 1)))
