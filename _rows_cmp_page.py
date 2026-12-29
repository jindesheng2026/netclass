# -*- coding: utf-8 -*-
"""打印某页改造前后的行序列，供肉眼核对。"""
import sys, re
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber, review_kit as RK, textkit
from _rows_recover_dry import lines_of, recover

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')

rid = int(sys.argv[1]); pno = int(sys.argv[2])
pdf = RK.to_pdf(rid)
with pdfplumber.open(pdf) as doc:
    page = doc.pages[pno - 1]
    g = textkit._gutter_x(page, min_words=20)
    ls0 = lines_of(page, g)
    ls1, rec, chg = recover(ls0)
    for tag, ls in ((u'[原]', ls0), (u'[新]', ls1)):
        print(tag, '行', len(ls), 'gutter', g)
        srt = sorted(ls, key=lambda r: (r['col'], r['top']))
        for i, r in enumerate(srt):
            t = (r['text'] or '').strip().replace('\n', ' ')
            mark = '  <题号' if QNO.match(t) else ''
            print('   %02d c%d y%6.1f~%6.1f %s%s' % (i, r['col'], r['top'], r['bottom'], t[:88], mark))
    print('回收', rec)

