# -*- coding: utf-8 -*-
u"""对照：数学 PDF 卷 rich(几何重建) 开/关 的碎片度与分式还原"""
import sys, os, re, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import textkit
from textkit import _frag_score, _rows_rich

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
vols = [int(x) for x in sys.argv[1:] if x.isdigit()] or [739760, 739754, 731014]
import pdfplumber

for rid in vols:
    r = c.execute('SELECT name,path,subject FROM resources WHERE id=?', (rid,)).fetchone()
    if not r:
        continue
    print(u'=' * 70)
    print(u'卷%d %s' % (rid, (r['name'] or '')[:40]))
    with pdfplumber.open(r['path']) as pdf:
        tot = {'std': 0.0, 'rich': 0.0, 'n': 0}
        shown = 0
        for pno, page in enumerate(pdf.pages[:8]):
            textkit.script_mark_page(page)
            std = [x[0] for x in textkit._page_rows(page, False, False)[0]]
            rich = [x[0] for x in textkit._page_rows(page, False, True)[0]]
            fs, fr = sum(_frag_score(t) for t in std), sum(_frag_score(t) for t in rich)
            tot['std'] += fs; tot['rich'] += fr; tot['n'] += 1
            if fr < fs - 2 and shown < 6:
                shown += 1
                print(u'  p%d  碎片 std=%.0f rich=%.0f' % (pno + 1, fs, fr))
                for t in rich:
                    if u'/' in t or re.search(u'[\\u4e00-\\u9fff]，', t):
                        print(u'     R|', t[:110])
                        break
                for t in std:
                    if re.search(u'[\\d\\)]\\n?[\\d]', t) or u'/' in t:
                        print(u'     S|', t[:110])
                        break
        print(u'  前%d页 碎片合计 std=%.0f rich=%.0f  (rich 更低 %s)' % (tot['n'], tot['std'], tot['rich'], tot['rich'] < tot['std']))
