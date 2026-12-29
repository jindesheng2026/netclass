# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute('SELECT path,name FROM resources WHERE id=?',(734506,)).fetchone()
print(r[0] if r else 'NA'); print(r[1] if r else '')
print('exists',os.path.exists(r[0]) if r else '')
db.close()
