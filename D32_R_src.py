# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rids=[18248,733632,735270,735416,735756,735430,733668,733698,18294,19089,27079,26944,733174,51424,51423]
for rid in rids:
    r=db.execute("SELECT id,path,ext,quality FROM resources WHERE id=?",(rid,)).fetchone()
    if r: print(rid,r['ext'],r['quality'],'|',r['path'])
    else: print(rid,'NF')
db.close()
