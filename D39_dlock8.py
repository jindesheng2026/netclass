# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[2257464,2133536,2134354,2215969,2145835,2145884,2149730,2149779]
for qid in ids:
    q=con.execute("SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    ok=os.path.exists(q['path'])
    print('#%s rid%s 可读:%s'%(qid,q['resource_id'],ok))
    print('   ',q['path'])
con.close()
