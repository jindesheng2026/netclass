# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
G = "stem glob 'A.*' or stem glob 'A．*' or stem glob 'A、*' or stem glob 'A, *'"
Q = "pickable=1 and qtype in ('choice','multi') and (%s)" % G
print('题干以 A. 开头的在池题:', c.execute('select count(*) from questions where ' + Q).fetchone()[0])
print('涉及卷数:', c.execute('select count(distinct resource_id) from questions where ' + Q).fetchone()[0])
rows = c.execute('select resource_id,count(*) n,substr(stem,1,26) from questions where ' + Q + ' group by resource_id order by n desc limit 8').fetchall()
for r in rows:
    print('  rid=%s 题数=%s | %s' % (r[0], r[1], r[2]))
