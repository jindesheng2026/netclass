# -*- coding: utf-8 -*-
"""页级行切块诊断：打印 _page_rows 的行结构，并按 y_tolerance 2/4/6/8 对比行数。"""
import sys, io
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
import review_kit as RK
import textkit

rid = int(sys.argv[1]); pno = int(sys.argv[2])
p = RK.to_pdf(rid)
out = io.open(r'E:\jin\netclass\data\export\_rows_diag.txt', 'w', encoding='utf-8')
with pdfplumber.open(p) as doc:
    page = doc.pages[pno - 1]
    out.write(u'卷 %d 第 %d 页  %.0f×%.0f\n' % (rid, pno, page.width, page.height))
    rows, g = textkit._page_rows(page, False, False)
    out.write(u'gutter=%s  行数=%d\n' % (g, len(rows)))
    for i, (t, tp, bt, col) in enumerate(rows):
        out.write(u'  [%02d] c%d y%7.1f~%7.1f  %s\n' % (i, col, tp, bt, t[:95].replace(u'\n', u' ')))
    for tol in (2, 4, 6, 8, 10):
        try:
            n = len([1 for r in page.extract_text_lines(x_tolerance=2, y_tolerance=tol) if (r['text'] or '').strip()])
        except Exception as e:
            n = -1
        out.write(u'y_tol=%d -> %d 行\n' % (tol, n))
out.close()
print('done')
