# -*- coding: utf-8 -*-
r"""paper_dump.py —— 整卷逐题看题干首尾，找页眉/广告混入"""
import sqlite3, sys, re
DB = r'E:\jin\netclass\data\app.db'
rid = int(sys.argv[1])
c = sqlite3.connect(DB)
print('卷', rid, c.execute('select name from resources where id=?', (rid,)).fetchone()[0])
print('%-9s %-3s %-2s %-5s %s' % ('id', 'seq', 'pk', 'len', '尾 60 字'))
for qid, seq, pk, ln, tail, head in c.execute(
        "select id, seq, pickable, length(stem), substr(stem,-60), substr(stem,1,40)"
        " from questions where resource_id=? order by seq", (rid,)):
    print('%-9d %-3s %-2s %-5d %s' % (qid, seq, pk, ln, (tail or '').replace('\n', ' ')))
    print('         头: %s' % (head or '').replace('\n', ' '))
c.close()
