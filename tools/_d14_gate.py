# -*- coding: utf-8 -*-
"""查为什么知识点汇编卷能过试卷形态门"""
import os, sys, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import parser
OUT = os.path.join(BASE, 'data', 'export')
for rid in ('18641', '18324', '44283', '48668'):
    p = os.path.join(OUT, '_d11_ctx2', '%s.txt' % rid)
    if not os.path.exists(p):
        p = os.path.join(OUT, '_d11_ctx', '%s.txt' % rid)
    if not os.path.exists(p):
        print(rid, '无缓存')
        continue
    t = open(p, encoding='utf-8').read()
    opt = parser.OPT_LINE.findall(t)
    blank = parser.BLANK_RE.findall(t)
    print('rid=%s 选项行 %d，填空线 %d，行长 %d' % (rid, len(opt), len(blank), len(t)))
    if opt:
        print('   选项行样本:', [x.strip()[:16] for x in opt[:4]])
    if blank:
        print('   填空样本:', blank[:5])
