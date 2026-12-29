# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import stemjunk
S=[u'已知 x=2，求 3x-1 的值．\n页\n3.3 一元一次不等式的解法 分层练习（学生版）',
   u'（24-25 七年级下·江苏盐城·期中）如图，\n求面积．\n页\n专题 05 相似三角形（解析版）',
   u'计算：\n（1）2+3；\n（2）4+5．',
   u'a\nb\nc\nd\ne\nf\n页\n页\n页\n页\n页',
   u'【来源】第11讲 对数-【暑假自学课】']
for s in S:
    n,d=stemjunk.scan(s)
    print('---')
    print('删:',d)
    print('新:',n.replace(u'\n',' / '))
