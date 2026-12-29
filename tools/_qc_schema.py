# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
for t in ('questions', 'resources'):
    print('\n== %s ==' % t)
    for r in c.execute('PRAGMA table_info(%s)' % t):
        print('  %-18s %s' % (r['name'], r['type']))
print('\n样例 resources:')
r = c.execute("SELECT * FROM resources LIMIT 1").fetchone()
for k in r.keys():
    v = str(r[k])[:80]
    print('  %-16s %s' % (k, v))
print('\n样例 questions:')
r = c.execute("SELECT * FROM questions LIMIT 1").fetchone()
for k in r.keys():
    v = str(r[k])[:80].replace('\n', ' ')
    print('  %-16s %s' % (k, v))
c.close()
