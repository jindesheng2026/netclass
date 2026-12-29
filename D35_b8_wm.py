# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for qid in (2135451,2136100,2136466,2148383,2148414,2148440,2148487):
    q=db.execute("SELECT stem,answer FROM questions WHERE id=?",(qid,)).fetchone()
    print('### #%d ans=[%s]'%(qid,q[1]))
    print(repr(q[0]))
    print()
db.close()
