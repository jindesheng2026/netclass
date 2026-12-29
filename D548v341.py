# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
r=db.execute('SELECT answer,analysis FROM questions WHERE id=?',(341306,)).fetchone()
print('ANS:',repr(r['answer']))
print('ANA:',repr(r['analysis']))
db.close()
