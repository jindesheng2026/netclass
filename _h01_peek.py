# -*- coding: utf-8 -*-
import os
import sqlite3
import sys

sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
r = cur.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
                          q.has_answer,q.pickable,q.txt_bad,q.kp
                   from questions q where q.id=1919616""").fetchone()
res = cur.execute('select name,path,subject,grade,stage from resources where id=?', (r['resource_id'],)).fetchone()
print('#%s rid=%s seq=%s qtype=%s pick=%s txt_bad=%s' % (r['id'], r['resource_id'], r['seq'], r['qtype'], r['pickable'], r['txt_bad']))
print('卷:', res['name'], '|', res['path'])
print('--- STEM ---')
print(r['stem'])
print('--- OPTIONS ---')
print(r['options'])
print('--- ANSWER ---')
print(r['answer'])
print('--- ANALYSIS ---')
print((r['analysis'] or '')[:1200])
print('kp:', r['kp'])
con.close()
