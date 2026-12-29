# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
for rid in (13316, 53583, 53595):
    print('==== rid', rid)
    r = c.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    print(' ', r['name'])
    for q in c.execute('SELECT id,seq,stem FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq', (rid,)):
        print('  #%s seq%s %r' % (q['id'], q['seq'], (q['stem'] or '')[:70]))
