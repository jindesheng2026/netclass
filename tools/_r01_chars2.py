# -*- coding: utf-8 -*-
"""R01 诊断2：按 matrix 精确基线聚类，看上下标/分数真实结构"""
import sqlite3, sys
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
rid = int(sys.argv[1])
pg = int(sys.argv[2]) if len(sys.argv) > 2 else 0
y0 = float(sys.argv[3]) if len(sys.argv) > 3 else 155
y1 = float(sys.argv[4]) if len(sys.argv) > 4 else 190
r = c.execute("SELECT path FROM resources WHERE id=?", (rid,)).fetchone()
import pdfplumber
with pdfplumber.open(r['path']) as pdf:
    page = pdf.pages[pg]
    cs = [ch for ch in page.chars if ch['text'].strip() and y0 <= ch['top'] <= y1]
    print('字符', len(cs))
    for ch in sorted(cs, key=lambda x: (x['top'], x['x0'])):
        m = ch.get('matrix') or (0, 0, 0, 0, 0, 0)
        print('x0=%6.1f top=%6.1f bot=%6.1f sz=%4.1f base=%6.1f | %s' %
              (ch['x0'], ch['top'], ch['bottom'], ch['size'], m[5], ch['text']))
