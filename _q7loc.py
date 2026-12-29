# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

CASES = [
    (741543, r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\鲁教版（五四制）\2.2 简单的轴对称图形（分层练习）.pdf', [u'尺规作图']),
    (740250, r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\沪教版（五四制）\第11讲 相交线与平行线 单元综合检测（重点）（解析版）_2.pdf', [u'三条不同的直线']),
    (732391, r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\沪教版\【沪教54】七下数学同步学与练-25春\第04讲 一元一次不等式 单元综合检测（重点）（解析版）.pdf', [u'是关于 x 的一元一次不等式']),
    (741078, r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\北京版\6.1 整式的加减（分层练习）.pdf', [u'化简']),
    (743291, r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\未标注城市\【华师】7上数学期中卷【第1-3.3章】.pdf', [u'非零的有理数']),
]

for rid, path, kws in CASES:
    print('=' * 100)
    print('rid%d' % rid, path[-40:])
    try:
        doc = fitz.open(path)
    except Exception as e:
        print('  打开失败', e)
        continue
    print('  页数', len(doc))
    for kw in kws:
        pages = []
        for i in range(len(doc)):
            if kw in doc[i].get_text():
                pages.append(i + 1)
        print('  关键词 %s -> 页 %s' % (kw, pages[:12]))
    doc.close()
