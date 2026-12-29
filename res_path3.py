# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for rid in (27166,26798,18251,25198,19490):
    r=db.execute('SELECT id,path,name,ext FROM resources WHERE id=?',(rid,)).fetchone()
    ex=os.path.exists(r[1]) if r and r[1] else 'NA'
    print(rid,'exists=',ex,'|',r[1] if r else None)
db.close()
