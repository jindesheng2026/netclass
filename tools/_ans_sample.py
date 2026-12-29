# -*- coding: utf-8 -*-
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
for rid in (35386, 36738, 19935, 29122, 34085, 35588, 45512, 40778):
    rows = con.execute('SELECT id, stem, answer FROM questions WHERE resource_id=? ORDER BY id LIMIT 4', (rid,)).fetchall()
    name = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()[0]
    print('\n=== %s %r' % (rid, name[:60]))
    for r in rows:
        print('  #%d 题干 %r | 答案 %r' % (r['id'], (r['stem'] or '')[:70], (r['answer'] or '')[:40]))
