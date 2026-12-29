# -*- coding: utf-8 -*-
"""对比：get_text 的 FFFD 行 vs texttrace 同位置字符的原始 unicode"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf

PDF = r'D:\资料库\01 教学资源\初中数学压轴题\2025年初三解答题14-18题专项突破-02(答案).pdf'
doc = pymupdf.open(PDF)
page = doc[0]
print('=== get_text 含 FFFD 的行 ===')
for l in (page.get_text() or '').split('\n'):
    if '\ufffd' in l:
        print(repr(l))

print('\n=== texttrace 按 y 分组的同区域 ===')
chars = []
for sp in page.get_texttrace():
    for (uni, gid, org, bbox) in sp.get('chars') or ():
        chars.append((round(org[1], 1), round(org[0], 1), uni, gid, sp.get('font')))
rows = {}
for y, x, uni, gid, fn in chars:
    rows.setdefault(y, []).append((x, uni, gid))
for y in sorted(rows)[:30]:
    line = sorted(rows[y])
    txt = ''.join(chr(u) if u and u != 0xFFFD else '�' for _, u, _ in line)
    print(' y=%.1f %r' % (y, txt[:120]))
doc.close()
