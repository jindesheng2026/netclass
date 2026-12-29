# -*- coding: utf-8 -*-
"""D249 双栏检测实测：打印每页检出的栏间空白、行序前若干行"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import os
import pdfplumber
import textkit as T
import db

def probe(path, pages=2, show=18):
    print('FILE', os.path.basename(path))
    with pdfplumber.open(path) as pdf:
        for pno, page in enumerate(pdf.pages[:pages]):
            g = T._gutter_x(page)
            rows, _ = T._page_rows(page, False)
            print('  p%d gutter=%s rows=%d' % (pno + 1, ('%.1f' % g) if g else None, len(rows)))
            for r in rows[:show]:
                print('    [c%d] %s' % (r[3], r[0][:70]))
    print()

rows = db.qall("""SELECT r.id, r.path FROM resources r WHERE r.ext='.pdf' AND r.question_count>10
                  ORDER BY r.question_count DESC LIMIT 40""")
args = sys.argv[1:]
if args:
    for a in args:
        probe(a)
else:
    for r in rows[:8]:
        p = r['path']
        if p and os.path.exists(p):
            probe(p)
