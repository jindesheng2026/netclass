# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[1851312,1851315,1851319,1860381,1848823,1857021]
for qid in ids:
    q=con.execute('SELECT id,rid,stem,options,answer,analysis FROM questions q WHERE q.id=?',(qid,)).fetchone() if False else con.execute('SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*70); print('#%s rid%s ans=%s'%(qid,q['resource_id'],repr(q['answer'])))
    print('STEM:',repr(q['stem'])); print('OPTS:',repr(q['options'])[:200])
    print('ANA:',repr(q['analysis']))
con.close()
