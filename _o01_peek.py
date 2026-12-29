# -*- coding: utf-8 -*-
import sqlite3, json
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=900)
c.execute('PRAGMA busy_timeout=900000')
cur = c.cursor()
q = cur.execute("""SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer,pickable,is_final,images
FROM questions WHERE id=1721028""").fetchone()
cols = ['id','rid','seq','qtype','stem','options','answer','analysis','has_answer','pickable','is_final','images']
for k, v in zip(cols, q):
    print('-' * 30, k)
    print(v)
r = cur.execute("SELECT resource_id, title, src FROM resources WHERE id=?", (q[1],)).fetchone()
print('-' * 30, 'resource', r)
