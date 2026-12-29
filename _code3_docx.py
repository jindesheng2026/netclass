# -*- coding: utf-8 -*-
import sys, os
import docx

JOBS = [
    (r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市龙岗区联邦学校等两校2022-2023学年八年级上学期期中数学试卷 （原卷版）.docx',
     [u'圆柱', u'蜂蜜'], '1285118'),
    (r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市罗湖区2022-2023学年八年级上学期期中考试 数学试卷 （原卷版）.docx',
     [u'折叠', u'对应点'], '1293412'),
    (r'D:\资料库\01 教学资源\初中\八年级\数学\专项训练\专题02 勾股定理相关折叠问题分类训练（6种类型48道）（学生版）.docx',
     [u'折痕', u'对角线'], '1271458'),
]

for path, kws, tag in JOBS:
    print('\n' + '=' * 90)
    print(tag, os.path.basename(path)[:50])
    if not os.path.isfile(path):
        print('  文件不存在')
        continue
    d = docx.Document(path)
    paras = [p.text.strip() for p in d.paragraphs]
    for i, t in enumerate(paras):
        if not t:
            continue
        if all(k in t for k in kws):
            print('  [%d] %s' % (i, t[:600]))
    print('  总段数', len(paras))
