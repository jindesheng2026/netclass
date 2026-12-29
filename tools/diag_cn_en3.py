# -*- coding: utf-8 -*-
"""看语文/英语整卷的尾部与答案区形态，定位答案没被识别的原因。"""
import os, re, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import textkit, parser

CASES = [
    r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\语文中考专项',
    r'E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\英语中考专项',
]

def find(name_key, subj_base):
    for root, _, files in os.walk(subj_base):
        for f in files:
            if name_key in f and f.lower().endswith(('.doc', '.docx', '.pdf')):
                return os.path.join(root, f)
    return None

for key, base in (('期末模拟卷01', CASES[0]), ('必刷80题', CASES[1])):
    p = find(key, base)
    if not p:
        print(key, '没找到'); continue
    print('=' * 18, os.path.basename(p))
    lines, _ = textkit.extract_text_lines(p, None, 'x', subsup=True)
    txt = [x if isinstance(x, str) else str(x) for x in lines]
    print('总行 %d' % len(txt))
    print('--- 尾 18 行 ---')
    for x in txt[-18:]:
        print('  |', x[:90])
    print('--- 含「答案」行 ---')
    for i, x in enumerate(txt):
        if '答案' in x or '评分' in x:
            print('  %4d | %s' % (i, x[:90]))
    print()
