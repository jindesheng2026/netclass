# -*- coding: utf-8 -*-
"""用字体 gid→unicode 反查，修 surrogate/FFFD/PUA 三类乱码"""
import sys, io
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf
from fontTools.ttLib import TTFont

PDF = r'D:\资料库\01 教学资源\初中数学压轴题\2025年初三解答题14-18题专项突破-02(答案).pdf'
doc = pymupdf.open(PDF)
page = doc[0]

g2u = {}
for f in page.get_fonts(full=True):
    xref, basefont = f[0], f[3]
    try:
        buf = doc.extract_font(xref)[3]
        tt = TTFont(io.BytesIO(buf), fontNumber=0, lazy=False)
        cmap = tt.getBestCmap() or {}
        order = tt.getGlyphOrder()
    except Exception:
        continue
    n2u = {v: k for k, v in cmap.items()}
    m = {}
    for gid, name in enumerate(order):
        u = n2u.get(name)
        if u is not None:
            m[gid] = u
    if m:
        g2u[basefont] = m

def bad(u):
    return u == 0xFFFD or (0xD800 <= u <= 0xDFFF) or (0xE000 <= u <= 0xF8FF) or u == 0

lines = {}
n_fix = n_all = 0
for sp in page.get_texttrace():
    fn = sp.get('font') or ''
    base = next((k for k in g2u if k.endswith(fn) or fn.endswith(k)), None)
    for (uni, gid, org, bbox) in sp.get('chars') or ():
        u = uni or 0
        ch = chr(u) if 0 < u < 0x110000 and not (0xD800 <= u <= 0xDFFF) else '�'
        n_all += 1
        if bad(u) and base:
            cand = g2u[base].get(gid)
            if cand:
                ch = chr(cand); n_fix += 1
        lines.setdefault(round(org[1], 1), []).append((round(org[0], 1), ch))
print('字符 %d，修复 %d' % (n_all, n_fix))
for y in sorted(lines)[:34]:
    txt = ''.join(c for _, c in sorted(lines[y]))
    if '�' in txt or y in (409.7, 415.9, 399.9, 405.8):
        print(' y=%.1f %r' % (y, txt[:130]))
doc.close()
