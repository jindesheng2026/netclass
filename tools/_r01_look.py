# -*- coding: utf-8 -*-
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
import textkit
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
rid = int(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
lines, imgs = textkit.extract_pdf(r['path'], rich=True)
print('卷', r['name'], '行', len(lines))
for l in lines[:n]:
    print(' ', l[:110])
