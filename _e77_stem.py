# -*- coding: utf-8 -*-
"""D437 step8: 只作用于题干 + 独占一行的情形，并出样张核对"""
import os
import re
import sys
import json
import random
import collections
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

IMG_RE = re.compile(r'【IMG:([^】]+)】')
rows = json.load(open(r"E:\jin\netclass\data\export\_d437_ink.json", encoding='utf-8'))


def is_standalone(text, img):
    m = None
    for mm in IMG_RE.finditer(text):
        if os.path.basename(mm.group(1)) == img:
            m = mm
            break
    if not m:
        return None
    b = IMG_RE.sub('', text[:m.start()])
    a = IMG_RE.sub('', text[m.end():])
    return (not b.strip()) or (not a.strip()) \
        or re.search(r'\n[ \t]*$', b) is not None or re.match(r'^[ \t]*\n', a) is not None


hits = []
for r in rows:
    if r['field'] != 'stem' or r['kind'] == 'none' or r.get('wmf'):
        continue
    if not (110 <= r['w'] <= 340 and 50 <= r['h'] <= 130 and r['h'] / float(r['w']) >= 0.30):
        continue
    sa = is_standalone(r['text'], r['img'])
    if not sa:
        continue
    r['new_w'] = int(min(360, max(240, round(r['w'] * 2.0))))
    hits.append(r)

print('题干独占一行命中 %d 条 / %d 题' % (len(hits), len({x['id'] for x in hits})))
print('原 kind：', collections.Counter(x['kind'] for x in hits))
print('原显示宽：', collections.Counter(x['disp_w'] for x in hits).most_common(8))
json.dump(hits, open(r"E:\jin\netclass\data\export\_d437_plan2.json", 'w', encoding='utf-8'), ensure_ascii=False)

random.seed(11)
picks = random.sample(hits, min(24, len(hits)))

W, H = 1180, 1090
sheet = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(sheet)
fp = r"C:\Windows\Fonts\msyh.ttc"
f1 = ImageFont.truetype(fp, 14)
f2 = ImageFont.truetype(fp, 12)
d.rectangle([0, 0, W, 48], fill=(32, 38, 48))
d.text((16, 12), u'D437 复核样张：题干独占一行的 110~340px 小图（若是插图的就该放大）',
       font=ImageFont.truetype(fp, 19), fill='white')
x0, y0 = 14, 58
cw, ch, imgbox = 232, 168, (198, 108)
for i, r in enumerate(picks):
    cx = x0 + (i % 5) * cw
    cy = y0 + (i // 5) * ch
    p = os.path.join(web.config.MEDIA_DIR, str(r['rid']), r['img'])
    try:
        im = Image.open(p).convert('RGB')
        im.thumbnail(imgbox)
        sheet.paste(im, (cx + (cw - im.width) // 2 - 6, cy + (imgbox[1] - im.height) // 2))
    except Exception:
        d.text((cx, cy + 40), u'读图失败', font=f1, fill=(200, 0, 0))
    d.rectangle([cx - 8, cy - 6, cx + cw - 18, cy + ch - 14], outline=(210, 214, 220))
    d.text((cx - 2, cy + imgbox[1] + 4), u'#%s %s %dx%d' % (r['id'], r['kind'], r['w'], r['h']),
           font=f1, fill=(40, 46, 56))
    d.text((cx - 2, cy + imgbox[1] + 24),
           u'现%s→新%s 墨%.2f' % (r['disp_w'], r['new_w'], r['inkh']), font=f2, fill=(120, 126, 136))
sheet.save(r"E:\jin\netclass\data\export\_d437_sheet2.png")
print('样张 %d -> _d437_sheet2.png' % len(picks))
