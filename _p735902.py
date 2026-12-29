# -*- coding: utf-8 -*-
import docx
p=r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题（5-10）】\专项07-平面直角坐标系（2）-专题训练.docx'
d=docx.Document(p)
for i,pa in enumerate(d.paragraphs):
    if u'平行于y轴' in pa.text or u'n为' in pa.text and u'线段AB' in pa.text:
        print('[%d] %r' % (i, pa.text))
