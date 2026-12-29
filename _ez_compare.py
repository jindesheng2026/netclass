# -*- coding: utf-8 -*-
"""#1696739 渲染尺寸前后对照 + 同类抽样"""
import sys, os, re, random
sys.path.insert(0, r'E:\jin\netclass')
import db, app
from PIL import Image, ImageDraw

MED = r'E:\jin\netclass\data\media'
IMG = re.compile(r'【IMG:([^】]+)】')

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    stem = c.execute('select stem from questions where id=1696739').fetchone()[0]

src = os.path.join(MED, '733551', 'p733551_005.png')

# 两种档位：旧 1.15em、新 3.20em（正文 15px）
def scaled(h_em):
    px_h = int(round(15 * h_em))
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    nw = max(1, int(round(w * px_h / float(h))))
    return im.resize((nw, px_h))

old = scaled(1.15)
new = scaled(3.20)

PAD, TOP = 24, 46
W = max(old.width, new.width) * 2 + 140
H = max(old.height, new.height) * 2 + 120
canvas = Image.new('RGB', (max(W, 900), H), 'white')
d = ImageDraw.Draw(canvas)
d.text((PAD, 12), 'BEFORE  max-height:1.15em (%dpx)' % old.height, fill='#c00')
d.text((PAD + 320, 12), 'AFTER  max-height:3.20em (%dpx)' % new.height, fill='#080')
y = TOP + 20
# 2 倍放大肉眼可辨
canvas.paste(old.resize((old.width * 2, old.height * 2)), (PAD, y))
canvas.paste(new.resize((new.width * 2, new.height * 2)), (PAD + 320, y))
d.rectangle([PAD, y, PAD + old.width * 2, y + old.height * 2], outline='#f99')
d.rectangle([PAD + 320, y, PAD + 320 + new.width * 2, y + new.height * 2], outline='#9c9')

p = r'data\export\图片小_1696739_前后_20261213.png'
canvas.save(p)
print('对比图', p, canvas.size)
print('旧尺寸 %dx%d  新尺寸 %dx%d' % (old.width, old.height, new.width, new.height))
