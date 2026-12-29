# -*- coding: utf-8 -*-
"""验证 2：扫整卷，找含 U+FFFD 的页，按 gid 还原"""
import sys, io, re
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf
from fontTools.ttLib import TTFont

PDF = r'D:\资料库\01 教学资源\初中数学压轴题\2025年初三解答题14-18题专项突破-02(答案).pdf'
doc = pymupdf.open(PDF)

def build_maps(page, doc):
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
        name2uni = {v: k for k, v in cmap.items()}
        m = {}
        for gid, name in enumerate(order):
            u = name2uni.get(name)
            if u is not None:
                m[gid] = u
        if m:
            g2u[basefont] = m
    return g2u

for pi in range(doc.page_count):
    page = doc[pi]
    if '\ufffd' not in (page.get_text() or ''):
        continue
    print('==== 页', pi + 1)
    g2u = build_maps(page, doc)
    chars = []
    for sp in page.get_texttrace():
        fn = sp.get('font') or ''
        base = next((k for k in g2u if k.endswith(fn) or fn.endswith(k)), None)
        for (uni, gid, org, bbox) in sp.get('chars') or ():
            c = chr(uni) if uni else ''
            fx = c
            if uni == 0xFFFD and base:
                u = g2u[base].get(gid)
                if u:
                    fx = chr(u)
            chars.append((round(org[1], 1), round(org[0], 1), c, fx))
    rows = {}
    for y, x, c, fx in chars:
        rows.setdefault(y, []).append((x, c, fx))
    for y in sorted(rows):
        line = sorted(rows[y])
        raw = ''.join(c for _, c, _ in line)
        fxd = ''.join(fx for _, _, fx in line)
        if '\ufffd' in raw:
            print(' y=%.1f' % y)
            print('   前: %r' % raw[:150])
            print('   后: %r' % fxd[:150])
    break
doc.close()
