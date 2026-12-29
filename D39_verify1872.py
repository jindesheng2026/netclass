# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute('SELECT stem,answer,analysis FROM questions WHERE id=1872655').fetchone()
print('stem:',q['stem']); print('ans:',q['answer']); print('ana:',q['analysis'])
con.close()
