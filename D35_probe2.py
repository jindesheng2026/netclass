# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in db.execute("SELECT id,options,images FROM questions WHERE pickable=1 AND options NOT IN ('[]','') LIMIT 3"):
    print('opt',q['id'],repr(q['options'])[:240])
for q in db.execute("SELECT id,images FROM questions WHERE pickable=1 AND images NOT IN ('[]','') LIMIT 3"):
    print('img',q['id'],repr(q['images'])[:240])
db.close()
