# -*- coding: utf-8 -*-
"""诊断：FFFD 到底出自哪个字体、gid 是多少、该字体有没有可用 cmap"""
import sys, io, collections
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf
from fontTools.ttLib import TTFont

PDF = r'D:\资料库\01 教学资源\初中数学压轴题\2025年初三解答题14-18题专项突破-02(答案).pdf'
doc = pymupdf.open(PDF)
page = doc[0]

cnt = collections.Counter()
detail = collections.Counter()
for sp in page.get_texttrace():
    fn = sp.get('font') or ''
    for (uni, gid, org, bbox) in sp.get('chars') or ():
        cnt[uni] += 1
        if uni == 0xFFFD or (uni and 0xE000 <= uni <= 0xF8FF):
            detail[(fn, uni, gid)] += 1
print('字符码位分布（前 12）:', [(hex(k), v) for k, v in cnt.most_common(12)])
print('异常字符明细:')
for (fn, uni, gid), n in detail.most_common(20):
    print('  font=%s uni=%s gid=%s 次数=%d' % (fn, hex(uni), gid, n))

print('\n各字体 cmap 可用性:')
for f in page.get_fonts(full=True):
    xref, basefont = f[0], f[3]
    buf = doc.extract_font(xref)[3]
    try:
        tt = TTFont(io.BytesIO(buf), fontNumber=0, lazy=False)
        cm = tt.getBestCmap() or {}
        order = tt.getGlyphOrder()
        print('  %s: cmap=%d glyphs=%d post=%s' % (basefont, len(cm), len(order), 'post' in tt))
    except Exception as e:
        print('  %s: 打不开 %s' % (basefont, str(e)[:60]))
doc.close()
