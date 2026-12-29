# -*- coding: utf-8 -*-
import re
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id,stem,analysis from questions where stem like '%步骤%'").fetchall()
print('题干含「步骤」', len(rows))
hit = []
for q, s, a in rows:
    s = s or ''
    a = a or ''
    if not re.search(u'指出.{0,14}(错误|错)步骤|错误步骤的序号|解答过程.{0,6}错误|做题过程', s):
        continue
    if re.search(u'①', s):
        continue
    hit.append((q, s.rstrip()[-30:], bool(re.search(u'①', a)), a.rstrip()[-50:]))
print('候选', len(hit))
for h in hit[:16]:
    print(' ', h[0], repr(h[1]), '解析有①:', h[2], '||', repr(h[3]))
print('解析里有①的：', sum(1 for h in hit if h[2]))
