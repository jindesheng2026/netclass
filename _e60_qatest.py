# -*- coding: utf-8 -*-
import sqlite3
import sys
sys.path.insert(0, r"E:\jin\netclass")
import qa

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.execute('PRAGMA busy_timeout=900000')
con.row_factory = sqlite3.Row
for qid in (1912283, 1931523, 1912894, 1913027, 1918715, 1735042):
    r = con.execute('select * from questions where id=?', (qid,)).fetchone()
    d = dict(r)
    print('#%s' % qid, qa.check_q(d) or '无命中')
print('闸门含 stem_garbled:', 'stem_garbled' in qa.GATE_BLOCK, qa.GATE_BLOCK.get('stem_garbled'))
