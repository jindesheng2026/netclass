# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
r=con.execute("SELECT * FROM questions WHERE id=1850154").fetchone()
d=dict(r)
for k in ['id','resource_id','seq','qtype','stem','options','answer','analysis','images','has_answer','pickable']:
    print('==',k,'=='); print(repr(d.get(k)))
log=con.execute("SELECT code,action,detail,at FROM q_review_log WHERE qid=? ORDER BY id DESC LIMIT 3",(1850154,)).fetchall()
print('=== log ===')
for x in log: print(dict(x))
con.close()
