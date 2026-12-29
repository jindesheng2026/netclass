# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
frag=re.compile(r'[𝐴-𝑍𝑎-𝑧]\n\s*=')
ids=[916837,1846071,1876457,1901038,1892928,1902702]
for qid in ids:
    r=db.execute("SELECT id,resource_id,stem,analysis,answer FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: continue
    print('#%d rid%s'%(qid,r['resource_id']))
    print('  STEM:',repr(r['stem'][:160]))
    print('  ANA :',repr((r['analysis'] or '')[:160]))
    print('  ANS :',repr(r['answer']))
db.close()
