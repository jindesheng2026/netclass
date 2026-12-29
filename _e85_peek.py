# -*- coding: utf-8 -*-
"""D438 peek: #1763644 字段与上下文"""
import sqlite3
import re

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
q = cur.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.analysis,
                          q.answer,q.has_answer,q.images,q.pickable,q.txt_bad,q.cond_reason,q.score,q.points
                   from questions q where q.id=1763644""").fetchone()
if not q:
    print('NOT FOUND')
    raise SystemExit
for k in q.keys():
    print('== %s ==' % k)
    print(q[k])
    print()
r = cur.execute("select id,name,path,subject,grade,stage from resources where id=?", (q['resource_id'],)).fetchone()
print('== 卷 ==', dict(r) if r else None)

# 是否被 D436 的序号对修复动过
for t in ('_d436_r_bak', '_d436_bak', '_d435_bak'):
    try:
        row = cur.execute('select * from %s where id=1763644' % t).fetchone()
        print('== %s ==' % t, dict(row) if row else None)
    except Exception as e:
        print(t, 'ERR', e)

# 同卷同序号其它题、相邻题
print('\n== 同卷 seq 15~21 ==')
for x in cur.execute("select id,seq,qtype,substr(stem,1,80) s from questions where resource_id=? and seq between 15 and 21 order by seq", (q['resource_id'],)):
    print(dict(x))
con.close()
