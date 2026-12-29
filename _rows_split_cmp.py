# -*- coding: utf-8 -*-
"""对一卷按「改前/改后」行结构切题，逐题打印，看题号归属是否修正。"""
import sys, re, io
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber, review_kit as RK, textkit
from _rows_recover_dry import lines_of, recover

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')

rid = int(sys.argv[1])
p0, p1 = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, 10)
pdf = RK.to_pdf(rid)
out = io.open(r'E:\jin\netclass\data\export\_split_cmp.txt', 'w', encoding='utf-8')
with pdfplumber.open(pdf) as doc:
    for pno in range(p0, p1 + 1):
        page = doc.pages[pno - 1]
        g = textkit._gutter_x(page, min_words=20)
        ls0 = lines_of(page, g)
        ls1, rec, chg = recover(ls0)
        out.write(u'\n==== 页 %d  (吸附 %d)\n' % (pno, rec))
        for tag, ls in ((u'改前', ls0), (u'改后', ls1)):
            out.write(u'--- %s\n' % tag)
            cur = None
            for r in sorted(ls, key=lambda x: (x['col'], x['top'])):
                t = (r['text'] or '').strip()
                m = QNO.match(t)
                if m:
                    cur = m.group(1)
                    out.write(u'  [%s] %s\n' % (cur, t[:120]))
                elif cur:
                    out.write(u'      + %s\n' % t[:120])
out.close()
print('done')

