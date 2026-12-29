# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in [1960524]:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    for k in ['id','resource_id','seq','qtype','stem','options','answer','analysis','images','has_answer']:
        print(k,'=',repr(q[k])[:220])
con.close()
