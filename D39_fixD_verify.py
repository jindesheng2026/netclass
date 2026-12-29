# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in [2257464,2133536,2134354,2145835,2149779,2215969]:
    q=con.execute('SELECT id,stem,analysis,answer FROM questions WHERE id=?',(qid,)).fetchone()
    print('#%s'%qid); print('  STEM:',q['stem']); print('  ANA :',q['analysis'][:150].replace('\n',' / ')); print()
con.close()
