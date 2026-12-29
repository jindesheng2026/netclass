# -*- coding: utf-8 -*-
"""D438 上标连字渲染影响面 + 抽样"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
RX = re.compile(u'[\u2070\u00b9\u00b2\u00b3\u2074-\u2079]{2,}')
rows = cur.execute("""select id,stem from questions
                      where stem glob '*²*' or stem glob '*³*' or stem glob '*⁰*'
                         or stem glob '*⁴*' or stem glob '*⁵*' or stem glob '*⁶*'
                         or stem glob '*⁷*' or stem glob '*⁸*' or stem glob '*⁹*'""").fetchall()
print('含上标字形题', len(rows))
hit = [(r['id'], r['stem']) for r in rows if RX.search(r['stem'] or '')]
print('含≥2 连字题', len(hit))
for qid, st in hit[:14]:
    m = RX.search(st)
    print(' #%s …%s …' % (qid, st[max(0, m.start() - 22):m.end() + 12].replace('\n', ' ')))
con.close()
