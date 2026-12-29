# -*- coding: utf-8 -*-
"""15 题原卷定位 + 裁页"""
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'

JOBS = [
    (1289639, r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\深圳百合八上期末数学试卷（含答案解析）_校考.pdf',
     [u'长方体的底面边长分别为']),
    (1947828, r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\华师版\【华师】八上数学一课一练-新版\11.5 因式分解（分层练习）.pdf',
     [u'阅读材料', u'因式分解为']),
    (1280969, r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\月考\广东省深圳市2021-2022学年八年级下学期2月月考数学试题（解析版）.pdf',
     [u'所有整数解的和']),
    (1960343, r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级下册\八下数学\北京版-新版\【北京】八下数学一课一练-新版\16.1 一元二次方程（分层练习）.pdf',
     [u'一个根', u'2020x']),
    (1949044, r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\沪教（五四制）\【沪教54】八上数学一课一练-新版\19.2.3 实数与数轴（分层练习）.pdf',
     [u'与表示数', u'的距离是']),
    (1286138, r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期末\2021-2022学年广东省深圳市福田区八年级（下）期末数学试卷_2.pdf',
     [u'的值为0', u'的值为 0']),
    (1948501, r'E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\华师版\【华师】八上数学专项练习-新版\第11章 整式的乘除（易错题）.pdf',
     [u'的值为']),
    (2110183, r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\期末\2023-2024学年深圳市高级中学7上期末数学试卷及答案.pdf',
     [u'下列说法正确的是']),
]

for qid, path, kws in JOBS:
    print('\n== #%d' % qid)
    if not os.path.isfile(path):
        print('  文件不存在', path)
        continue
    doc = fitz.open(path)
    print('  总页', doc.page_count)
    found = []
    for pno in range(doc.page_count):
        t = doc[pno].get_text()
        if all(k in t for k in kws):
            found.append(pno)
    print('  命中页(0-based):', found[:8], '共', len(found))
    for pno in found[:3]:
        pix = doc[pno].get_pixmap(dpi=200)
        fn = os.path.join(OUT, 'q%d_p%d_20261214.png' % (qid, pno + 1))
        pix.save(fn)
        print('   → %s' % os.path.basename(fn))
    doc.close()
