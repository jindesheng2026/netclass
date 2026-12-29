# -*- coding: utf-8 -*-
import json
import re
import sqlite3
import sys

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
c.execute("PRAGMA busy_timeout=900000")

TAGS = [u'【题型', u'【点睛', u'【分析', u'【解答', u'【点评', u'【考点', u'【解析', u'【详解',
        u'【小问', u'【专题', u'【注意', u'【答案']
apply = '--apply' in sys.argv
BAC = []
skip = []

for q, a in c.execute("select id,answer from questions where answer like '%【%'").fetchall():
    pos = [a.find(t) for t in TAGS if a.find(t) >= 0]
    if not pos:
        continue
    p = min(pos)
    head = a[:p].strip()
    if head:
        head = head.rstrip(u'．.。 \n')
    if head and re.search(u'[？?]', head):
        skip.append(q)
        continue
    if head:
        new = head
    else:
        # 【答案 【IMG:x】】... 形态：取出包裹里的图
        m = re.match(u'^【答案\\s*(【IMG:[^】]*】)\\s*】', a)
        if m:
            new = m.group(1)
        else:
            skip.append(q)
            continue
    if new != a:
        BAC.append((q, a, new))

print('A 待改', len(BAC), '无法判（跳过）', len(skip))
for q, o, n in BAC[:16]:
    print(' ', q, '|', repr(o[:80].replace('\n', ' / ')), '=>', repr(n[:60].replace('\n', ' / ')))
json.dump([(q, o, n) for q, o, n in BAC], open(r"E:\jin\netclass\data\_l10_bac.json", 'w', encoding='utf-8'),
          ensure_ascii=False)
if apply:
    c.execute("create table if not exists _d445b_bak (id INTEGER, field TEXT, old TEXT, new TEXT)")
    c.executemany("insert into _d445b_bak values (?,?,?,?)", [(q, 'answer', o, n) for q, o, n in BAC])
    c.executemany("update questions set answer=? where id=?", [(n, q) for q, o, n in BAC])
    c.commit()
    print('已写库', len(BAC))
