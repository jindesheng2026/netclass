# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db

CH = [u'\u208a', u'\u2081', u'\u2099', u'\u0394', u'\u03b4', u'\u1d45', u'\u2093']
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for ch in CH:
        n1 = c.execute("select count(*) from questions where pickable=1 and stem like ?", ('%' + ch + '%',)).fetchone()[0]
        n2 = c.execute("select count(*) from questions where pickable=1 and analysis like ?", ('%' + ch + '%',)).fetchone()[0]
        print(repr(ch), u'stem', n1, u'analysis', n2)
    # 样例
    for kw in [u'\u208a', u'\u0394']:
        rows = c.execute("select id,substr(stem,1,90) from questions where pickable=1 and stem like ? limit 3", ('%' + kw + '%',)).fetchall()
        for r in rows:
            print('  ', tuple(r)[0], tuple(r)[1].replace('\n', ' ')[:88])
