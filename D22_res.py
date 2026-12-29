# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
cols=[c[1] for c in db.execute("PRAGMA table_info(resources)")]
print("resources cols:",cols)
for rid in (13002,13003,13010,13011,13005,13007,13004):
    r=db.execute("SELECT * FROM resources WHERE id=?",(rid,)).fetchone()
    print(rid, r)
db.close()
