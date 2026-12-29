# -*- coding: utf-8 -*-
import os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import parser
L = ['701．（22-23七年级下·上海黄浦·期末）现有2cm，3cm，5cm，6cm长的四根木棒，任选其中的三根组成三角形，那么可以组成三角形的个数有（    ）',
     'A．1个  B．2个  C．3个  D．4个',
     '【答案】B',
     '【分析】根据三角形的三边关系进行判断即可．',
     '【详解】四条木棒的所有组合：2，3，5和2，3，6和3，5，6和2，5，6，',
     '702．下一题题干']
qs = parser.parse_lines(L)
for q in qs:
    print('#%s %s ans=[%s] ana=[%s] stem=%s' % (q['seq'], q['qtype'], (q.get('answer') or '')[:30],
          (q.get('analysis') or '')[:20], (q['stem'] or '')[:60]))
print('--- 再测（不带例字编号，直接用 1．） ---')
L2 = [x.replace('701．', '1．').replace('702．', '2．') for x in L]
for q in parser.parse_lines(L2)[:1]:
    print('#%s ans=[%s] stem=%s' % (q['seq'], (q.get('answer') or '')[:30], (q['stem'] or '')[:60]))
