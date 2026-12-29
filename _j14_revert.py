# -*- coding: utf-8 -*-
"""D443 回退：B 族只保留选项（2 5→2√5），题干不动（+ 2 y 不是 + √2 y）"""
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

rows = cur.execute("select id,old,new from _d443_bak where field='stem' and kind='B'").fetchall()
print('回退题干', len(rows))
for r in rows:
    cur.execute('update questions set stem=? where id=?', (r['old'], r['id']))
cur.execute("delete from _d443_bak where field='stem' and kind='B'")
con.commit()
print('剩备份', cur.execute('select count(*) from _d443_bak').fetchone()[0])
for qid in (714159, 1175479):
    r = cur.execute('select stem,options from questions where id=?', (qid,)).fetchone()
    print('#%s %r | %s' % (qid, r['stem'][:110], r['options']))
print('池量', cur.execute('select count(*) from questions where pickable=1').fetchone()[0])
con.close()
