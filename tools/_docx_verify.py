# -*- coding: utf-8 -*-
from docx import Document
p = r'E:\jin\netclass\金老师网校-使用说明.docx'
d = Document(p)
print('段落', len(d.paragraphs), '图片', len(d.inline_shapes))
for i, s in enumerate(d.paragraphs[:24]):
    t = s.text.strip()
    print('%2d [%s] %s' % (i, s.style.name, (t or '（图片段落）')[:80]))
print('\n第一节内图片宽度:', [round(sh.width.cm, 2) for sh in d.inline_shapes])
