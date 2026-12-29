# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
FIX=[1734334,1838170,1839739,1849696,1861651,1862341,1952448,1957891,2125895,2188857,2192379,2192387,2192888,2205416,2205421,2205432,2205434,2205435,2211350,2227076,2258911,2259128,2259134,2259491]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in FIX:
    r=db.execute('SELECT resource_id,answer FROM questions WHERE id=?',(q,)).fetchone()
    rid=r[0]
    p=db.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    ex=os.path.exists(p[0]) if p and p[0] else 'NA'
    print(q,'rid',rid,'ex',ex,'|',(p[0] if p else 'NA'))
db.close()
