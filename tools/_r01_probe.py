# -*- coding: utf-8 -*-
u"""R01 抽样：看 '1 1 1' 类题干到底长什么样"""
import os, sys, sqlite3, random
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,seq,stem,pickable FROM questions WHERE stem LIKE '%1 1 1%'").fetchall()
print(u'总数 %d，其中在池 %d' % (len(rows), sum(1 for r in rows if r['pickable'])))
random.seed(7)
for r in random.sample(rows, 25):
    print(u'\n#%s rid=%s seq=%s pick=%s' % (r['id'], r['resource_id'], r['seq'], r['pickable']))
    print((r['stem'] or u'')[:120].replace('\n', u' ⏎ '))
