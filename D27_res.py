# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
for rid in (735246,733890):
    r=db.execute("SELECT * FROM resources WHERE id=?",(rid,)).fetchone()
    if r:
        print('='*80)
        for k in r.keys(): print(f'  {k}={r[k]}')
db.close()
