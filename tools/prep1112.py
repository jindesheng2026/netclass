# -*- coding: utf-8 -*-
r"""prep1112.py —— ①看图块坐标 ②合成第2题四选项图"""
import fitz, os, sqlite3
from PIL import Image

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
p = c.execute("select path from resources where id=1112").fetchone()[0]
c.close()
d = fitz.open(p)

print('== 第4页 文本块 ==')
pg = d[3]
for b in pg.get_text('blocks'):
    x0, y0, x1, y1, t = b[0], b[1], b[2], b[3], b[4].replace('\n', ' ')[:40]
    print('  (%.0f,%.0f)-(%.0f,%.0f)  %s' % (x0, y0, x1, y1, t))
print('\n页面尺寸 %.0f x %.0f' % (pg.rect.width, pg.rect.height))

print('\n== 第4页 图像块 ==')
for im in pg.get_images(full=True):
    print('  xref', im[0], 'w', im[2], 'h', im[3])
for r in pg.get_image_rects(pg.get_images(full=True)[0][0]) if pg.get_images() else []:
    print('  rect', r)

d.close()

# 合成第2题四选项：A=p1_4 B=p1_3 C=p1_2 D=p1_1
base = r'E:\jin\netclass\data\media\1112'
order = [('A', 'p1112_p1_4.png'), ('B', 'p1112_p1_3.png'), ('C', 'p1112_p1_2.png'), ('D', 'p1112_p1_1.png')]
imgs = [Image.open(os.path.join(base, f)).convert('RGBA') for _, f in order]
H = max(i.height for i in imgs)
scale = [i.resize((int(i.width * H / i.height), H)) for i in imgs]
gap, pad = 40, 20
W = sum(i.width for i in scale) + gap * 3 + pad * 2
canvas = Image.new('RGBA', (W, H + pad * 2 + 40), (255, 255, 255, 0))
x = pad
for i in scale:
    canvas.paste(i, (x, pad), i)
    x += i.width + gap
canvas.save(os.path.join(base, 'p1112_q2opts.png'))
print('\n合成 -> p1112_q2opts.png  %dx%d' % canvas.size)
for l, f in order:
    im = Image.open(os.path.join(base, f))
    print('  %s <- %s (%dx%d)' % (l, f, im.width, im.height))
