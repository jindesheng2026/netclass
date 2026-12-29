# -*- coding: utf-8 -*-
import os, sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import importlib.util
spec = importlib.util.spec_from_file_location('a2', r'E:\jin\netclass\tools\cm3_ans2.py')
a2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)
import textkit
con = sqlite3.connect(r'file:E:\jin\netclass\data\app.db?mode=ro', uri=True)
con.row_factory = sqlite3.Row
rid = int(sys.argv[1])
r = con.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
lines, _ = textkit.extract_text_lines(r['path'], None, 'dbg')
zi, how = a2.find_zone(lines)
blocks = a2.answer_blocks(lines, zi)
print('nums:', [n for n, _t in blocks][:45])
for i, (n, t) in enumerate(blocks[:3]):
    print(i, n, repr(t[:60]))