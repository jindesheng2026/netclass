# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, r"E:\jin\netclass")
import textkit

path = r"D:\资料库\01 教学资源\初中\九年级\数学\00 未分类\广东省深圳市龙岗区2022--2023学年九年级上学期阶段性训练数学试卷（解析版）.docx"
out = textkit.extract_text_lines(path, media_dir=None, prefix='x')
lines = out[0] if isinstance(out, tuple) else out
print('行数', len(lines))
for i, l in enumerate(lines):
    if '3.23' in l or 'ax²' in l or '0.09' in l:
        for j in range(max(0, i - 1), min(len(lines), i + 3)):
            print('%d %r' % (j, lines[j][:200]))
        print('---')
