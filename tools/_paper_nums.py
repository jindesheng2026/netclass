# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import parser, review_kit
try:
    import pymupdf
except Exception:
    import fitz as pymupdf
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
c.row_factory = sqlite3.Row
rr = dict(c.execute('SELECT * FROM resources WHERE id=9346').fetchone())
pdf = review_kit.to_pdf(9346)
doc = pymupdf.open(pdf)
lines = []
for p in range(doc.page_count):
    lines.extend(doc[p].get_text().split('\n'))
doc.close()
got = parser.parse_lines(lines, keep_num=True, subject=rr.get('subject') or '')
for i, g in enumerate(got):
    print('%2d num=%-4s | %-42s | %s' % (i, g.get('num'), (g.get('stem') or '')[:42].replace('\n', ' '),
                                        ','.join(str(x)[:10] for x in (g.get('options') or [])[:4])))
