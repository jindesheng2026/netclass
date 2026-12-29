# -*- coding: utf-8 -*-
import re
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id,resource_id,stem,analysis from questions where stem like '%错误步骤%'").fetchall()
print('题干含「错误步骤」', len(rows))
hit = []
for q, rid, s, a in rows:
    s = s or ''
    a = a or ''
    if not re.search(u'①', a):
        continue
    if not re.search(u'⑤', a):
        continue
    if re.search(u'①', s):
        continue
    hit.append((q, rid, s.rstrip()[-24:], a.rstrip()[-46:]))
print('错解 5 步落在解析里的', len(hit))
for h in hit:
    print(' ', h[0], 'rid', h[1], repr(h[2]), '||', repr(h[3]))
