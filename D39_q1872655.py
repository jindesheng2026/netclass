# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute("SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=1872655").fetchone()
if not q: print('不在库'); con.close(); sys.exit()
for k in q.keys():
    print(k,'=',repr(q[k]))
# 护栏
for t,col in (('golden','golden_truth'),('answers','answers'),('manual','manual_block')):
    c=con.execute(f"SELECT count(*) c FROM {col} WHERE qid=?",(q['id'],)).fetchone()['c']
    print('护栏',t,c)
con.close()
