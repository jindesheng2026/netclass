# -*- coding: utf-8 -*-
"""批量改品牌：金老师网校 -> AI金老师网校（仅模板展示层）。"""
import os
import io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, 'templates')

changed = []
for fn in sorted(os.listdir(TPL)):
    if not fn.endswith('.html'):
        continue
    p = os.path.join(TPL, fn)
    with io.open(p, 'r', encoding='utf-8') as f:
        s = f.read()
    o = s
    s = s.replace('金老师网校', '@@BRAND@@')
    s = s.replace('金老师', 'AI金老师')
    s = s.replace('@@BRAND@@', 'AI金老师网校')
    if s != o:
        with io.open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(s)
        changed.append(fn)

print('改动文件 %d 个：%s' % (len(changed), ', '.join(changed)))
