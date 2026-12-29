# -*- coding: utf-8 -*-
"""验证：按题号位置裁整题块图（分式题的唯一零错兜底）"""
import re, pymupdf

PDF = r'D:\资料库\01 教学资源\计算训练\初一计算训练\计算1000题-初一.pdf'
OUT = r'E:\jin\netclass\data\export'
doc = pymupdf.open(PDF)

for pi in (90,):
    pg = doc[pi]
    words = pg.get_text('words')
    marks = []
    for w in words:
        t = w[4].strip()
        if w[0] < 130 and re.fullmatch(r'\d{3}[、.．]', t):
            marks.append((w[1], int(t[:3]), w[0]))
    marks.sort()
    print('page %d 题号锚点 %d 个: %s' % (pi + 1, len(marks),
          [m[1] for m in marks]))
    for i, (y0, num, x0) in enumerate(marks):
        y1 = marks[i + 1][0] - 22 if i + 1 < len(marks) else y0 + 90
        clip = pymupdf.Rect(100, y0 - 46, 560, y1)
        pix = pg.get_pixmap(dpi=200, clip=clip)
        fn = OUT + r'\_crop53644_q%d.png' % num
        pix.save(fn)
        print('  裁 q%d  %s  %dx%d' % (num, fn, pix.width, pix.height))
