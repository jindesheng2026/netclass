# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import pymupdf as fitz

OUT = r'E:\jin\netclass\data\export'
CASES = [
    (740250, r'D:\资料库\01 教学资源\初中\七年级\数学\单元测试\沪教版（五四制）\第11讲 相交线与平行线 单元综合检测（重点）（解析版）_2.pdf', 1, 'q2131804_p2'),
    (741543, r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\鲁教版（五四制）\2.2 简单的轴对称图形（分层练习）.pdf', 2, 'q2107975_p3'),
    (741543, r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\鲁教版（五四制）\2.2 简单的轴对称图形（分层练习）.pdf', 15, 'q2107975_p16'),
    (732391, r'E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\沪教版\【沪教54】七下数学同步学与练-25春\第04讲 一元一次不等式 单元综合检测（重点）（解析版）.pdf', 3, 'q1865152_p4'),
    (743291, r'D:\资料库\01 教学资源\初中\七年级\数学\统考真题\未标注城市\【华师】7上数学期中卷【第1-3.3章】.pdf', 2, 'q2147245_p3'),
    (741078, r'D:\资料库\01 教学资源\初中\七年级\数学\同步练\北京版\6.1 整式的加减（分层练习）.pdf', 20, 'q2257041_p21'),
]
for rid, path, pno, name in CASES:
    doc = fitz.open(path)
    pg = doc[pno]
    pix = pg.get_pixmap(dpi=150)
    f = os.path.join(OUT, name + '_20261214.png')
    pix.save(f)
    print(f, pix.width, pix.height)
    doc.close()
