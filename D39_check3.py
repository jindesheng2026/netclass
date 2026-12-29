# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (2145884,1842915,2217670):
    r=con.execute("SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    print('='*60)
    print(qid,'rid',r['resource_id'])
    print('stem:',repr(r['stem']))
    print('ans:',repr(r['answer']))
    print('ana:',repr(r['analysis'])[:300])
    print('path:',r['path'])
con.close()
