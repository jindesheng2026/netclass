# -*- coding: utf-8 -*-
import fitz, sqlite3, os
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
p = c.execute("select path from resources where id=1112").fetchone()[0]
c.close()
d = fitz.open(p)
base = r'E:\jin\netclass\data\media\1112'

# 19 题圆图
pg4 = d[3]
imgs = pg4.get_images(full=True)
for im in imgs:
    for r in pg4.get_image_rects(im[0]):
        print('p4 xref%d  w%d h%d  rect(%.0f,%.0f,%.0f,%.0f)' % (im[0], im[2], im[3], r.x0, r.y0, r.x1, r.y1))
        if im[2] < 300 and im[3] < 300:
            clip = fitz.Rect(r.x0 - 2, r.y0 - 2, r.x1 + 2, r.y1 + 2)
            pix = pg4.get_pixmap(clip=clip, dpi=300)
            out = os.path.join(base, 'p1112_p4_3.png')
            pix.save(out)
            print('   -> 补裁', out, pix.width, 'x', pix.height)

for idx in (4, 5):
    pg = d[idx]
    print('\n== 第%d页图像块 ==' % (idx + 1))
    for im in pg.get_images(full=True):
        for r in pg.get_image_rects(im[0]):
            print('  xref%d w%d h%d rect(%.0f,%.0f,%.0f,%.0f)' % (im[0], im[2], im[3], r.x0, r.y0, r.x1, r.y1))
d.close()
