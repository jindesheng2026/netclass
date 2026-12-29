# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for rid in (15004,15005,16273,16277):
    r=db.execute("SELECT path,name FROM resources WHERE id=?",(rid,)).fetchone()
    print(rid,'存在',os.path.exists(r['path']) if r else None, r['name'] if r else '')
db.close()
