# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
r=con.execute("SELECT * FROM questions WHERE id=13604").fetchone()
if not r:
    print('13604 不在库'); raise SystemExit
d=dict(r)
for k in ['id','resource_id','seq','qtype','stem','options','answer','analysis','images','has_answer','opts_bad','cond_bad']:
    print(k,'=',repr(d.get(k))[:300])
con.close()
