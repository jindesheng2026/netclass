# -*- coding: utf-8 -*-
import os
import re
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
d = r"E:\jin\netclass\data\media\733156"
for n in (141, 142, 143, 144, 145, 146, 147, 148, 149):
    p = os.path.join(d, 'p733156_%d.png' % n)
    print(n, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '')
print()
rows = c.execute("select id,stem,analysis from questions where qtype in ('solve','fill') "
                 "and stem like '%如下%'").fetchall()
print('题干含「如下」', len(rows))
hit = []
for q, s, a in rows:
    s = s or ''
    a = a or ''
    if re.search(u'①|②', s):
        continue
    if not re.search(u'①', a):
        continue
    tail = s.rstrip()[-16:]
    hit.append((q, tail, a[-40:]))
print('步骤疑似切到解析', len(hit))
for h in hit[:14]:
    print(' ', h[0], repr(h[1]), '||', repr(h[2]))
