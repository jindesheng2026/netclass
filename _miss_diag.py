# -*- coding: utf-8 -*-
u"""诊断 31754 卷缺字：看 pdfplumber chars 与 pymupdf texttrace 的 gid/uni/字体"""
import sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber, pymupdf

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
r = c.execute('SELECT path FROM resources WHERE id=31754').fetchone()
doc = pymupdf.open(r['path'])
with pdfplumber.open(r['path']) as pdf:
    for pno, page in enumerate(pdf.pages):
        txt = page.extract_text() or ''
        if u'\u00b0' not in txt:
            continue
        print(u'第%d页' % (pno + 1))
        chars = page.chars
        s = ''.join((ch.get('text') or '') for ch in chars)
        i = s.find(u'\u00b0')
        if i < 0:
            continue
        print(u'  周边 pdfplumber chars:')
        for ch in chars[max(0, i - 26):i + 4]:
            print(u'    %r size=%.1f top=%.1f font=%s' % (ch.get('text'), ch['size'], ch['top'], ch['fontname'][:26]))
        print(u'  周边 pymupdf texttrace:')
        tp = doc[pno].get_texttrace()
        cnt = 0
        for span in tp:
            for ch2 in span['chars']:
                uni, gid, org, bbox = ch2[0], ch2[1], ch2[2], ch2[3]
                if cnt < 400:
                    cnt += 1
                    if 0x1D400 <= uni <= 0x1D7FF or uni == 0xFFFD or uni == 0:
                        print(u'    uni=%r gid=%d font=%s bbox=%s' % (chr(uni) if uni else None, gid, span['font'][:24], tuple(round(v, 1) for v in bbox)))
        # 列出本页字体
        print(u'  本页字体:', [f[3] for f in doc[pno].get_fonts(full=True)])
        break
