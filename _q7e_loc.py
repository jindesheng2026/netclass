# -*- coding: utf-8 -*-
import sys, os, re
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'

# 已知页码：裁页
JOBS = [
    (2147018, r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\未标注城市\【北师】七下数学期末必考题型-32大考点.pdf', [52, 53, 54]),
    (2123908, r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\人教版\专题9.2 平面直角坐标系中的面积问题【八大题型】（举一反三）（人教版2024）（解析版）.pdf', [22, 23, 24]),
    (2127613, r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\苏科版\【考点训练】05 一元一次不等式.pdf', [83, 84, 85]),
    (2138433, r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\湘教版\4.3 角（分层练习）.pdf', [10, 11, 12]),
    (2127308, r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\苏科版\【专项练习】专题04 整式乘法压轴题.pdf', [51, 52, 53]),
]

for qid, path, pages in JOBS:
    if not os.path.isfile(path):
        print('#%d 文件不存在' % qid, path)
        continue
    doc = fitz.open(path)
    print('#%d 总页 %d' % (qid, doc.page_count))
    for pno in pages:
        if pno < 0 or pno >= doc.page_count:
            continue
        pg = doc[pno]
        pix = pg.get_pixmap(dpi=200)
        fn = os.path.join(OUT, 'q%d_p%d_20261214.png' % (qid, pno + 1))
        pix.save(fn)
        print('  p%d -> %s (%dx%d)' % (pno + 1, os.path.basename(fn), pix.width, pix.height))
    doc.close()

# 未知页码：全文搜索
SRCH = [
    (2257184, r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\浙教版\2.1 有理数的加法（分层练习）.pdf', ['绝对值等于2']),
    (1274362, r'D:\资料库\01 教学资源\初中\八年级\数学\同步练\第四章 一次函数测试卷-八年级上册同步练（学生版）.pdf', ['内蒙古固阳']),
]

for qid, path, kws in SRCH:
    if not os.path.isfile(path):
        print('#%d 文件不存在' % qid, path)
        continue
    doc = fitz.open(path)
    print('#%d 总页 %d' % (qid, doc.page_count))
    for kw in kws:
        hits = []
        for i in range(doc.page_count):
            t = doc[i].get_text()
            if kw in t:
                hits.append(i)
        print('  关键词「%s」命中页: %s' % (kw, [h + 1 for h in hits]))
        if hits:
            for h in hits[:2]:
                pix = doc[h].get_pixmap(dpi=200)
                fn = os.path.join(OUT, 'q%d_p%d_20261214.png' % (qid, h + 1))
                pix.save(fn)
                print('    p%d -> %s' % (h + 1, os.path.basename(fn)))
    doc.close()
