# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rids=[744870,744616,744617,743593,744557,744549]
for rid in rids:
    r=db.execute("SELECT * FROM resources WHERE id=?",(rid,)).fetchone()
    if r:
        print('='*50,rid)
        for k in r.keys(): print(' ',k,'=',repr(r[k])[:90])
    else:
        print(rid,'无 resources 记录')
db.close()
