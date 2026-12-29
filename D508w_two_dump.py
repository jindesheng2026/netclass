# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in (1957751,1946199):
    q=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    print('='*74)
    if not q: print(qid,'不在库'); continue
    for k in q.keys():
        v=q[k]
        if v is not None and str(v)!='':
            print(f'  {k}: {str(v)[:260]}')
c.close()
