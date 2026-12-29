# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, r"E:\jin\netclass")
import textkit

P = r"E:\BaiduNetdiskDownload\初中整理266\九年级\中考专项\数学中考专项\中考数学专题复习\2023-2024年中考数学试卷（全国）\2024中考数学一模试卷（19份）\数学（浙江卷）.docx"
res = textkit.extract_text_lines(P, media_dir=None)
lines = res[0] if isinstance(res, tuple) else res
idx = None
for i, ln in enumerate(lines):
    if u'小汪' in ln:
        idx = i
        break
print('found at', idx, 'total', len(lines))
if idx is not None:
    for i in range(max(0, idx - 6), min(len(lines), idx + 40)):
        print(i, repr(lines[i]))
