# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
r=con.execute("SELECT * FROM questions WHERE id=2258472").fetchone()
if not r:
    print('2258472 不在库'); con.close(); raise SystemExit
d=dict(r)
for k in ['id','resource_id','seq','qtype','sub','stem','options','answer','analysis','images','has_answer','opts_bad','cond_bad','cond_reason','pickable','txt_bad','txt_reason']:
    print('==',k,'=='); print(repr(d.get(k))[:600])
print('=== resource ===')
res=con.execute("SELECT * FROM resources WHERE id=?",(d['resource_id'],)).fetchone()
if res: print(dict(res))
con.close()
