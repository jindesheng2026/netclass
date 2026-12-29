# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
t=db.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
p=db.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
print('total',t,'pool',p)
db.close()
