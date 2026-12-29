# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
cols=[r[1] for r in db.execute("PRAGMA table_info(resources)")]
print('resources 列',cols)
for rid in (14930,14931,14976,16361):
    r=db.execute("SELECT * FROM resources WHERE id=?",(rid,)).fetchone()
    if r:
        print('\nrid',rid)
        for k in r.keys(): print('  ',k,'=',str(r[k])[:120])
db.close()
