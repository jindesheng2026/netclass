# -*- coding: utf-8 -*-
"""D441 补：孤行 ∴ 后紧跟 ∵ 的重复符串 """
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
PAIR = re.compile(u'∴\\s*\\n\\s*∵')
rows = cur.execute("select id,stem,analysis,options from questions where stem like '%∴%' or analysis like '%∴%' or options like '%∴%'").fetchall()
hit = []
for r in rows:
    qid = r[0]
    for i, f in ((1, 'stem'), (2, 'analysis'), (3, 'options')):
        t = r[i] or ''
        if PAIR.search(t):
            hit.append((qid, f, t))
print('命中行', len(hit), '题', len(set(h[0] for h in hit)))
for h in hit[:5]:
    m = PAIR.search(h[2])
    print('  #%s [%s] %r' % (h[0], h[1], h[2][max(0, m.start() - 15):m.end() + 15].replace('\n', '⏎')))
con.close()
