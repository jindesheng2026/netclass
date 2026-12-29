# -*- coding: utf-8 -*-
"""可行性实验：内嵌公式字体能否用 fontTools 读回 cmap / post 字形名"""
import sys, io, json
sys.stdout.reconfigure(encoding='utf-8')
import fitz
from fontTools.ttLib import TTFont

PDF = r'D:\资料库\01 教学资源\初中数学压轴题\2025年初三解答题14-18题专项突破-02(答案).pdf'
doc = fitz.open(PDF)
page = doc[0]

print('=== 页面字体表 ===')
for f in page.get_fonts(full=True):
    print(' ', f)

print('\n=== texttrace 中 Cambria 段样本 ===')
n = 0
for sp in page.get_texttrace():
    fn = sp.get('font', '')
    if 'Cambria' not in fn and 'Symbol' not in fn:
        continue
    chars = sp.get('chars') or ()
    print(' span font=%s size=%s flags=%s' % (fn, sp.get('size'), sp.get('flags')))
    for ch in list(chars)[:12]:
        uni, gid, org, bbox = ch
        print('   uni=%r gid=%d org=(%.1f,%.1f)' % (uni, gid, org[0], org[1]))
    n += 1
    if n >= 3:
        break

print('\n=== 内嵌字体 cmap 尝试 ===')
for f in page.get_fonts(full=True):
    xref, ext, ftype, basefont = f[0], f[1], f[2], f[3]
    if 'Cambria' not in basefont and 'Symbol' not in basefont:
        continue
    try:
        name, fext, ctype, buf = doc.extract_font(xref)
    except Exception as e:
        print('  extract 失败', basefont, e); continue
    print('  字体 %s xref=%s ext=%s 大小=%d' % (basefont, xref, fext, len(buf or b'')))
    if not buf:
        continue
    try:
        tt = TTFont(io.BytesIO(buf), fontNumber=0, lazy=False)
    except Exception as e:
        print('   fontTools 打不开:', e); continue
    # 该字体里有哪些码位 → 字形名
    cmap = tt.getBestCmap() or {}
    print('    cmap 条目', len(cmap), '示例', list(cmap.items())[:6])
    if 'post' in tt:
        order = tt.getGlyphOrder()
        print('   glyph 数', len(order), '示例', order[:12])
        # 找某个非 ASCII 字形的名字
        for gid in (1, 2, 3, 10, 30):
            if gid < len(order):
                print('    gid %d -> %s' % (gid, order[gid]))
    # ToUnicode 表
    try:
        tu = tt['cmap'].tables
        for t in tu:
            print('    cmap 子表 platform=%s enc=%s fmt=%s 条目=%d' % (
                t.platformID, t.platEncID, t.format, len(t.cmap)))
    except Exception:
        pass
doc.close()
