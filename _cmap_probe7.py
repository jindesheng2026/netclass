# -*- coding: utf-8 -*-
u"""探路2：找含乱码的页，用 pymupdf texttrace 的 gid + 坐标，把乱码还原"""
import sys, io, sqlite3, collections
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber, pymupdf
from fontTools.ttLib import TTFont, TTCollection

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 739760
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
r = c.execute('SELECT path,name FROM resources WHERE id=?', (RID,)).fetchone()
path = r['path']
doc = pymupdf.open(path)

CM = {}
for i in range(doc.page_count):
    for f in doc[i].get_fonts(full=True):
        xref, base = f[0], f[3]
        if base in CM:
            continue
        try:
            nm, ext, sub, buf = doc.extract_font(xref)
            try:
                tt = TTFont(io.BytesIO(buf))
                cmap = tt.getBestCmap() or {}
                g2u = {tt.getGlyphID(g): u for u, g in cmap.items()}
            except Exception:
                col = TTCollection(io.BytesIO(buf))
                cmap = col.fonts[0].getBestCmap() or {}
                g2u = {col.fonts[0].getGlyphID(g): u for u, g in cmap.items()}
            CM[base] = g2u
        except Exception as ex:
            CM[base] = {}
print('字体表:', {k[:22]: len(v) for k, v in CM.items() if v})

# 找第一个含乱码的页
target = None
with pdfplumber.open(path) as pdf:
    for pno, p in enumerate(pdf.pages):
        bad = [ch for ch in p.chars if ch.get('text') and (ord(ch['text'][0]) == 0xFFFD or 0xD800 <= ord(ch['text'][0]) <= 0xDFFF)]
        if bad:
            target = pno
            print('\n第%d页 乱码 char %d' % (pno + 1, len(bad)))
            break
if target is None:
    print('全卷没有找到 U+FFFD/代理区字符'); sys.exit(0)

# pymupdf：该页 texttrace，按坐标找同一字符的 gid
page = doc[target]
fix = {}
for span in page.get_texttrace():
    font = span.get('font') or b''
    fn = font.decode('latin-1') if isinstance(font, (bytes, bytearray)) else str(font)
    for ch in span.get('chars', []):
        uni, gid = ch[0], ch[1]
        bb = ch[3]
        if uni != 0xFFFD and not (0xD800 <= uni <= 0xDFFF):
            continue
        g2u = CM.get(fn) or {}
        u = g2u.get(gid)
        if u:
            fix[(round(float(bb[0]), 1), round(float(bb[1]), 1))] = u
print('texttrace 可还原 %d 处' % len(fix))
for k, u in list(fix.items())[:8]:
    print('   %s -> %r (U+%04X)' % (k, chr(u), u))

# 应用到 pdfplumber chars
with pdfplumber.open(path) as pdf:
    p = pdf.pages[target]
    before = p.extract_text() or ''
    n = 0
    for ch in p.chars:
        t = ch.get('text') or ''
        if not t:
            continue
        o = ord(t[0])
        if o != 0xFFFD and not (0xD800 <= o <= 0xDFFF):
            continue
        key = (round(float(ch['x0']), 1), round(float(ch['top']), 1))
        u = fix.get(key)
        if u is None:
            for kk, uu in fix.items():
                if abs(kk[0] - float(ch['x0'])) < 3 and abs(kk[1] - float(ch['top'])) < 3:
                    u = uu; break
        if u:
            ch['text'] = chr(u); n += 1
    after = p.extract_text() or ''
    print('\n替换 %d 个字符' % n)
    print('  修复前 U+FFFD =', before.count(u'\ufffd'))
    print('  修复后 U+FFFD =', after.count(u'\ufffd'))
    print('  修复后片段: %r' % after[:220])
doc.close()
