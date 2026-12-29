# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import sqlite3
import textkit

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
r = cur.execute('select r.path, q.seq from questions q join resources r on r.id=q.resource_id where q.id=1700868').fetchone()
lines, media = textkit.extract_text_lines(r['path'], media_dir=None, prefix='r')
for i, ln in enumerate(lines):
    if u'绥化' in ln:
        print('hit line', i)
        for j in range(max(0, i - 3), min(len(lines), i + 6)):
            print(('[%d]' % j).rjust(5), lines[j][:170])
        print('---')
print('总行数', len(lines), '媒体', len(media))
con.close()
