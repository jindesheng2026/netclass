# -*- coding: utf-8 -*-
"""D437 step9: 第二批复核样张（40 张，另一随机种子）"""
import os
import json
import random
from PIL import Image, ImageDraw, ImageFont
import sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

hits = json.load(open(r"E:\jin\netclass\data\export\_d437_plan2.json", encoding='utf-8'))
random.seed(23)
picks = random.sample(hits, 40)

W, H = 1180, 1180
sheet = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(sheet)
fp = r"C:\Windows\Fonts\msyh.ttc"
f1 = ImageFont.truetype(fp, 13)
f2 = ImageFont.truetype(fp, 11)
d.rectangle([0, 0, W, 44], fill=(32, 38, 48))
d.text((16, 10), u'D437 第二批复核：40 张随机（看有没有把公式误当插图）',
       font=ImageFont.truetype(fp, 18), fill='white')
x0, y0 = 10, 52
cw, ch, imgbox = 232, 136, (196, 88)
for i, r in enumerate(picks):
    cx = x0 + (i % 5) * cw
    cy = y0 + (i // 5) * ch
    p = os.path.join(web.config.MEDIA_DIR, str(r['rid']), r['img'])
    try:
        im = Image.open(p).convert('RGB')
        im.thumbnail(imgbox)
        sheet.paste(im, (cx + (cw - im.width) // 2 - 6, cy + (imgbox[1] - im.height) // 2))
    except Exception:
        pass
    d.rectangle([cx - 6, cy - 4, cx + cw - 18, cy + ch - 8], outline=(212, 216, 222))
    d.text((cx - 1, cy + imgbox[1] + 2), u'#%s %s %dx%d 现%s' % (r['id'], r['kind'], r['w'], r['h'], r['disp_w']),
           font=f1, fill=(40, 46, 56))
sheet.save(r"E:\jin\netclass\data\export\_d437_sheet3.png")
print('ok 40')
