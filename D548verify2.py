# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2185186,1916510]:
    r=db.execute("SELECT options,images,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print('#%d ans=%r'%(q,r['answer'])); print(' opts:',r['options']); print(' img:',r['images'])
db.close()
