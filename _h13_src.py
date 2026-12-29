# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import sqlite3
import textkit

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
p = con.execute('select path from resources where id=736378').fetchone()[0]
lines = textkit.extract_text_lines(p, media_dir=None, prefix='x')
for i, l in enumerate(lines):
    if 'OD ' in l or '中位线' in l or 'BC = 2DE' in l or 'AD = BD' in l:
        for j in range(max(0, i - 1), min(len(lines), i + 3)):
            print(j, repr(lines[j])[:150])
        print('---')
