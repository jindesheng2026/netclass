# -*- coding: utf-8 -*-
"""验证：用内嵌字体 cmap 把 U+FFFD 字符按 gid 还原"""
import sys, io, re
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf
from fontTools.ttLib import TTFont

PDF = r'D:\资料库\01 教学资源\初中数学压轴题\2025年初三解答题14-18题专项突破-02(答案).pdf'
doc = pymupdf.open(PDF)
page = doc[0]

# 1) 建「字体名 → {gid: unicode}」
g2u = {}
for f in page.get_fonts(full=True):
    xref, ext, ftype, basefont = f[0], f[1], f[2], f[3]
    try:
        buf = doc.extract_font(xref)[3]
        tt = TTFont(io.BytesIO(buf), fontNumber=0, lazy=False)
        cmap = tt.getBestCmap() or {}
        order = tt.getGlyphOrder()
    except Exception as e:
        print('字体解析失败', basefont, e)
        continue
    name2uni = {v: k for k, v in cmap.items()}
    m = {}
    for gid, name in enumerate(order):
        u = name2uni.get(name)
        if u is not None:
            m[gid] = u
    g2u[basefont] = m
    print('%s: gid→uni %d 条' % (basefont, len(m)))

# 2) 逐字符：拿 (uni, gid, 位置)，FFFD 用 gid 还原
chars = []
for sp in page.get_texttrace():
    fn = (sp.get('font') or '')
    base = None
    for k in g2u:
        if k.endswith(fn) or fn.endswith(k):
            base = k
            break
    for (uni, gid, org, bbox) in sp.get('chars') or ():
        c = chr(uni) if uni else ''
        fixed = c
        if uni == 0xFFFD and base:
            u = g2u[base].get(gid)
            if u:
                fixed = chr(u)
        chars.append((round(org[1], 1), round(org[0], 1), c, fixed, fn, gid))

# 3) 按行输出修复前后
rows = {}
for y, x, c, fx, fn, gid in chars:
    rows.setdefault(y, []).append((x, c, fx, fn, gid))
print('\n=== 按行（y=%.1f）修复前后 ===')
for y in sorted(rows)[:14]:
    line = sorted(rows[y])
    raw = ''.join(c for _, c, _, _, _ in line)
    fixed = ''.join(fx for _, _, fx, _, _ in line)
    if raw == fixed and 'FFFD' not in raw:
        continue
    print(' y=%.1f' % y)
    print('   前: %r' % raw[:120])
    print('   后: %r' % fixed[:120])
doc.close()
