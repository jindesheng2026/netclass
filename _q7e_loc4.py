# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'

# 1) #2257184 搜关键词
P1 = r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\浙教版\2.1 有理数的加法（分层练习）.pdf'
print('== 2257184 ==')
if os.path.isfile(P1):
    doc = fitz.open(P1)
    print('总页', doc.page_count)
    for kw in [u'绝对值等于', u'绝对值是', u'和等于']:
        hits = [i for i in range(doc.page_count) if kw in doc[i].get_text()]
        print('  「%s」 -> 页 %s' % (kw, [h + 1 for h in hits]))
    # 打印前 3 页文本前 200 字
    for i in range(min(3, doc.page_count)):
        t = doc[i].get_text().replace('\n', ' ')
        print('  p%d: %s' % (i + 1, t[:200]))
    doc.close()
else:
    print('  文件不存在')

# 2) #1274362 找文件
D2 = r'D:\资料库\01 教学资源\初中\八年级\数学\同步练'
print('\n== 1274362 ==')
if os.path.isdir(D2):
    for f in sorted(os.listdir(D2)):
        print('  ', f)
else:
    print('  目录不存在', D2)
