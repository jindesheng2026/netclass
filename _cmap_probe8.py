# -*- coding: utf-8 -*-
u"""坐标验证：pdfplumber 行的 chars vs pymupdf texttrace 的 chars 是否同一坐标系"""
import sys, io, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber, pymupdf
from fontTools.ttLib import TTFont, TTCollection

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 739760
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
path = c.execute('SELECT path FROM resources WHERE id=?', (RID,)).fetchone()['path']
doc = pymupdf.open(path)

CM = {}
for i in range(min(doc.page_count, 3)):
    for f in doc[i].get_fonts(full=True):
        base = f[3]
        if base in CM:
            continue
        try:
            nm, ext, sub, buf = doc.extract_font(f[0])
            try:
                tt = TTFont(io.BytesIO(buf))
            except Exception:
                tt = TTCollection(io.BytesIO(buf)).fonts[0]
            cmap = tt.getBestCmap() or {}
            CM[base] = {tt.getGlyphID(g): u for u, g in cmap.items()}
        except Exception as ex:
            CM[base] = {}
print('字体:', {k[:24]: len(v) for k, v in CM.items() if v})

with pdfplumber.open(path) as pdf:
    p = pdf.pages[0]
    lines = p.extract_text_lines(x_tolerance=2, y_tolerance=4)
    print('第1页 行数', len(lines))
    print('行对象字段:', list(lines[0].keys()) if lines else None)
    for ln in lines[:6]:
        t = (ln['text'] or '').strip()
        chs = ln.get('chars') or []
        print('\n行 %r' % t[:60])
        print('   bbox x0=%.1f x1=%.1f top=%.1f bottom=%.1f chars=%d' %
              (ln['x0'], ln['x1'], ln['top'], ln['bottom'], len(chs)))
        print('   前几个 char:', [(round(ch['x0'], 1), round(ch['top'], 1), ch['text'], ch['fontname'][:18]) for ch in chs[:8]])

pg = doc[0]
print(u'\npymupdf texttrace 第1页 CambriaMath 段:')
for span in pg.get_texttrace():
    f0 = span.get('font') or ''
    fn = f0.decode('latin-1') if isinstance(f0, (bytes, bytearray)) else str(f0)
    if 'Cambria' not in fn:
        continue
    for ch in span.get('chars', []):
        uni, gid, org, bb = ch
        u = CM.get('DCWGQU+CambriaMath', {}).get(gid)
        print(u'   orig=U+%04X gid=%-5s x=%.1f y=%.1f cmap=%r' %
              (uni, gid, bb[0], bb[1], chr(u) if u else None))
doc.close()
