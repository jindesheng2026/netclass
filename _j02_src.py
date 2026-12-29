# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import sqlite3
import textkit
from PIL import Image

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
for rid, kw in ((735505, u'闭 合 电 路'), (736073, u'化简')):
    path = con.execute('select path from resources where id=?', (rid,)).fetchone()[0]
    print('=' * 70, '\n', path)
    out = textkit.extract_text_lines(path, media_dir=None, prefix='x')
    lines = out[0] if isinstance(out, tuple) else out
    print('行数', len(lines))
    idx = [i for i, l in enumerate(lines) if kw in l or u'闭合电路' in l]
    for i in idx[:3]:
        for j in range(max(0, i - 1), min(len(lines), i + 8)):
            print('  %d %r' % (j, lines[j][:160]))
        print('  ---')
con.close()

p = r'E:\jin\netclass\data\media\735505\p735505_006.png'
im = Image.open(p)
print(p, im.size)
