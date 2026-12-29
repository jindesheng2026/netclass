# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[2257464,2133536,2134354,2215969,2145835,2145884,2149730,2149779]
for qid in ids:
    q=con.execute("SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    print('='*70)
    print('#%s rid%s seq%s type%s ans=%s'%(qid,q['resource_id'],q['seq'],q['qtype'],repr(q['answer'])))
    print('STEM:',repr(q['stem']))
    print('OPTS:',repr(q['options'])[:160])
    print('ANA:',repr(q['analysis'])[:300])
con.close()
