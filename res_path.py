# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for rid in (56697,18862):
    r=db.execute('SELECT id,path,name,ext FROM resources WHERE id=?',(rid,)).fetchone()
    print(rid,r,'exists=',os.path.exists(r[1]) if r and r[1] else 'NA')
db.close()
