# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('列:', [c[1] for c in con.execute('PRAGMA table_info(users)')])
for r in con.execute("SELECT * FROM users ORDER BY id LIMIT 12"):
    d = dict(r)
    pw = d.get('password') or d.get('pwd') or ''
    print(d.get('id'), d.get('username'), d.get('name'), d.get('role'), 'pw=', (pw[:14] + '…') if len(str(pw)) > 14 else pw)
