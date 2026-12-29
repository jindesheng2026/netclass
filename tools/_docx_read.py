# -*- coding: utf-8 -*-
from docx import Document
p = r'E:\jin\netclass\金老师网校-使用说明.docx'
d = Document(p)
print('段落数', len(d.paragraphs), ' 图片', len(d.inline_shapes), ' 表格', len(d.tables))
for i, s in enumerate(d.paragraphs):
    t = s.text.strip()
    if not t:
        continue
    print('%3d [%s] %s' % (i, s.style.name, t[:90]))
