# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
ids=[2257464,1842914,2133536,1842915,1899190,2186054,2134354,2215969,2259458,2145835,2145884,2149730,2149779,1845174,2258897]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in ids:
    q=con.execute("SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    print('='*70)
    print('#%s rid%s seq%s %s'%(qid,q['resource_id'],q['seq'],q['qtype']))
    print('  源:',q['path'])
    print('  stem:',repr(q['stem']))
    print('  ans :',repr(q['answer']))
    print('  ana :',repr(q['analysis']))
con.close()
