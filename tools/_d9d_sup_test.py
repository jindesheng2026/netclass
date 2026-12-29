# -*- coding: utf-8 -*-
"""验证 run 级上标/下标保留（卷 5909）"""
import os, sys, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import textkit

SRC = r"D:\资料库\01 教学资源\初中\七年级\数学\00 未分类\2.1整式练习题(含答案).doc"
lines, imgs = textkit.extract_doc(SRC)
print('行数', len(lines), '图', len(imgs))
for i, ln in enumerate(lines):
    if any(k in ln for k in ('二次多项式', '单项式次数为3', '最高次项', '整式中，单项式')):
        print('---', i)
        print(ln[:400])
        for j in range(i + 1, min(i + 3, len(lines))):
            print('  >', lines[j][:300])
