# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'

# 1849690
P1 = r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf'
if os.path.isfile(P1):
    doc = fitz.open(P1)
    print('1849690 总页', doc.page_count)
    for pno in (5, 6, 7):
        if pno >= doc.page_count:
            continue
        pix = doc[pno].get_pixmap(dpi=200)
        fn = os.path.join(OUT, 'q1849690_p%d_20261214.png' % (pno + 1))
        pix.save(fn)
        print('  p%d -> %s' % (pno + 1, os.path.basename(fn)))
    doc.close()
else:
    print('1849690 文件不存在', P1)

# 2140743
P3 = r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\月考\七年级数学第三次月考卷（全解全析）PDF版.pdf'
if os.path.isfile(P3):
    doc = fitz.open(P3)
    print('\n2140743 总页', doc.page_count)
    for pno in (1, 2):
        pix = doc[pno].get_pixmap(dpi=200)
        fn = os.path.join(OUT, 'q2140743_p%d_20261214.png' % (pno + 1))
        pix.save(fn)
        print('  p%d -> %s' % (pno + 1, os.path.basename(fn)))
    doc.close()
else:
    print('2140743 文件不存在')

# 2168652 docx
P2 = r'D:\资料库\01 教学资源\初中\八年级\数学\模拟卷\深圳卷02（教师版）.docx'
if os.path.isfile(P2):
    import docx
    d = docx.Document(P2)
    paras = [p.text.strip() for p in d.paragraphs]
    print('\n2168652 docx 段落数', len(paras))
    for i, t in enumerate(paras):
        if not t:
            continue
        if u'勾股数' in t or u'逆命题' in t or u'江夏' in t:
            print('  [%d] %s' % (i, t[:400]))
else:
    print('2168652 文件不存在')
