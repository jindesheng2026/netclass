# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1850049,1842914,1842915,1899190,2186054):
    q=con.execute('SELECT id,stem,answer,analysis FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*60)
    print('#%s ans=%s'%(qid,q['answer']))
    print(' stem:',q['stem'])
    print(' ana :',q['analysis'])
con.close()
