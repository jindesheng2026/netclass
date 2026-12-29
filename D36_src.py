# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for qid in (452659,453937,723276,1139512):
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    r=db.execute("SELECT * FROM resources WHERE id=?",(q['resource_id'],)).fetchone()
    print('#%d rid%s ext=%s'%(qid,q['resource_id'],r['ext']))
    print('  path:',r['path'])
    print('  S:',repr((q['stem'] or '')[:100]))
    print('  A:',repr((q['answer'] or '')))
db.close()
