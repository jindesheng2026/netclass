# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (2258897,1845174):
    q=con.execute('SELECT stem,answer,analysis,images FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*60); print('#%s ans=%s images=%s'%(qid,q['answer'],q['images']))
    print(' stem:',q['stem']); print(' ana:',q['analysis'])
con.close()
