# -*- coding: utf-8 -*-
import os,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in [1291572,1291578]:
    q=c.execute('SELECT analysis,options,sub FROM questions WHERE id=?',(qid,)).fetchone()
    print('='*72,qid)
    print('ANALYSIS:',q['analysis'])
c.close()
