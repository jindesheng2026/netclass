# -*- coding: utf-8 -*-
"""D436 S5 评估：同题内 x1 与 x² 同现（下标/上标两种写法混用）量级与抽样"""
import random
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("SELECT id,resource_id,stem,answer FROM questions WHERE pickable=1").fetchall()
hits = []
for id_, rid, st, an in rows:
    s = st or ''
    for v in 'xyabmnkpqst':
        if (v + '1') in s and (v + '\u00b2') in s and (v + '2') in s:
            hits.append((id_, rid, s[:120]))
            break
print('命中 %d / %d' % (len(hits), len(rows)))
random.seed(3)
for x in random.sample(hits, min(14, len(hits))):
    print('  #%-8d %s' % (x[0], re.sub(r'\s+', ' ', x[2])[:100]))
