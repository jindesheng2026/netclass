# -*- coding: utf-8 -*-
import sqlite3

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print('池量', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
print('manual_block', c.execute('select count(*) from manual_block').fetchone()[0])
for qid in (1742895, 1913600):
    r = c.execute('select pickable,stem from questions where id=?', (qid,)).fetchone()
    print('#%d pickable=%s %r' % (qid, r[0], r[1][:80]))
