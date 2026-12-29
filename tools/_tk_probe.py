# -*- coding: utf-8 -*-
"""看 textkit（真实解析路径）怎么读 53644 —— 定位到底是取字坏还是切题坏"""
import sys, os, re, time
sys.path.insert(0, r'E:\jin\netclass')
import textkit

path = r'D:\资料库\01 教学资源\计算训练\初一计算训练\计算1000题-初一.pdf'
t0 = time.time()
lines, images = textkit.extract_text_lines(path, r'E:\jin\netclass\data\media\_probe53644',
                                          'p53644', subsup=True)
print('行数', len(lines), '耗时 %.1fs' % (time.time() - t0))
txts = [l[2] if isinstance(l, (list, tuple)) else str(l) for l in lines]
PUA = re.compile(r'[\ue000-\uf8ff]')
print('含私用区残留的行：', sum(1 for t in txts if PUA.search(t or '')))
print('\n=== 含 0.4x 的行 ===')
for t in txts:
    if '0.4x' in (t or ''):
        print('  %r' % t[:120])
print('\n=== 含 1995x / 5989 的行 ===')
for t in txts:
    if '1995' in (t or '') or '5989' in (t or ''):
        print('  %r' % t[:120])
print('\n=== 前 12 行 ===')
for t in txts[:12]:
    print('  %r' % (t or '')[:110])
