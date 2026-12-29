# -*- coding: utf-8 -*-
u"""探路：pdfplumber char 的 cid/fontname + pymupdf 字体 cmap 反查可行性"""
import sys, os, io, sqlite3, collections
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber, pymupdf
from fontTools.ttLib import TTFont

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 739760
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
r = c.execute('SELECT path,name FROM resources WHERE id=?', (RID,)).fetchone()
path = r['path']
print('卷', RID, r['name'][:50])

doc = pymupdf.open(path)
# 1) 字体清单 + cmap
CM = {}
for i in range(min(doc.page_count, 4)):
    for f in doc[i].get_fonts(full=True):
        xref, ext, ftype, base = f[0], f[1], f[2], f[3]
        if base in CM:
            continue
        try:
            nm, e, sub, buf = doc.extract_font(xref)
            tt = TTFont(io.BytesIO(buf))
            cmap = tt.getBestCmap() or {}
            g2u = {}
            for uni, gn in cmap.items():
                try:
                    g2u.setdefault(tt.getGlyphID(gn), uni)
                except Exception:
                    pass
            CM[base] = g2u
            print('  字体 %-28s xref=%s cmap=%d' % (base[:28], xref, len(g2u)))
        except Exception as ex:
            print('  字体 %-28s 解不开: %s' % (base[:28], str(ex)[:50]))

# 2) pdfplumber chars
with pdfplumber.open(path) as pdf:
    p = pdf.pages[0]
    chars = p.chars
    print('\n第1页 chars %d，字段示例:' % len(chars))
    if chars:
        print(' ', {k: (str(v)[:40]) for k, v in chars[0].items() if k in
                     ('text', 'fontname', 'cid', 'size', 'upright', 'ncs')})
    bads = [ch for ch in chars if ch.get('text') and (ord(ch['text'][0]) == 0xFFFD or 0xD800 <= ord(ch['text'][0]) <= 0xDFFF)]
    print('  乱码 char %d' % len(bads))
    fixed = 0
    for ch in bads[:10]:
        nm = ch.get('fontname') or ''
        cid = ch.get('cid')
        hit = None
        for base, g2u in CM.items():
            if base == nm or (nm and base.split('+')[-1] == nm.split('+')[-1]):
                hit = g2u.get(cid)
                break
        print('   cid=%s font=%r -> %r' % (cid, nm[:26], chr(hit) if hit else None))
        if hit:
            fixed += 1
    txt = p.extract_text() or ''
    print('  页文本 U+FFFD 数 =', txt.count(u'\ufffd'))
doc.close()
