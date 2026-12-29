# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for rid in [16435,16433,16302,735450,735427,735467,733992,735408,735459,735430,735504,734091]:
    r=db.execute("SELECT path,name,ext FROM resources WHERE id=?",(rid,)).fetchone()
    p=r['path']
    print(rid,'exists=',os.path.exists(p),'|',p)
db.close()
