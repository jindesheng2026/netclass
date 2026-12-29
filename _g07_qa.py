# -*- coding: utf-8 -*-
"""看 qa 对两题的判定，以及 /qc/review 对该题的标注"""
import os
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import sqlite3
import qa

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
for qid in (1700868, 1752126):
    r = cur.execute('select * from questions where id=?', (qid,)).fetchone()
    d = dict(r)
    try:
        res = qa.check_q(d)
        print('#%s check_q -> %r' % (qid, res))
    except Exception as e:
        print('#%s check_q 异常 %r' % (qid, e))
con.close()
