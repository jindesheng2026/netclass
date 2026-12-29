# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
for qid in [1850154]:
    r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: print(qid,'不在库'); continue
    d=dict(r)
    for k in ['id','resource_id','seq','qtype','stem','options','answer','analysis','images','has_answer','opts_bad','cond_bad','txt_bad']:
        print('==',k,'=='); print(repr(d.get(k))[:700])
    res=con.execute("SELECT id,name,path,ext FROM resources WHERE id=?",(d['resource_id'],)).fetchone()
    print('=== resource ===',dict(res) if res else None)
con.close()
