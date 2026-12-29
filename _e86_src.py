# -*- coding: utf-8 -*-
"""D438 step2: 回到原卷看 #1763644 的真身（是否上标）"""
import os
import sys
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit

DOCX = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\初中数学【专项练习题（5-10）】\专项06-平方根与立方根-九大题型.docx"
print(os.path.exists(DOCX))
for subsup in (False, True):
    print('\n===== subsup=%s =====' % subsup)
    try:
        out = textkit.extract_text_lines(DOCX, media_dir=None, prefix='x', subsup=subsup)
        lines = out[0] if isinstance(out, tuple) else out
    except Exception as e:
        print('ERR', e)
        continue
    for i, ln in enumerate(lines):
        if '2022' in ln or ('1+x' in ln and '1' in ln):
            print(i, repr(ln[:200]))
