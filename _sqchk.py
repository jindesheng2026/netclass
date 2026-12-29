# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for pat in [u'%√%', u'%根号%', u'%sqrt%', u'%\\\\sqrt%']:
        n = c.execute("select count(*) from questions where pickable=1 and stem like ?", (pat,)).fetchone()[0]
        print(repr(pat), n)
    rows = c.execute("select id,substr(stem,1,120) from questions where pickable=1 and stem like '%√%' limit 8").fetchall()
    for r in rows:
        print(r[0], tuple(r)[1].replace('\n', ' ')[:110])
