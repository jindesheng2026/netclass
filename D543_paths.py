# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for rid in (737196,736018,736666):
    r=c.execute('SELECT path,ext FROM resources WHERE id=?',(rid,)).fetchone()
    print(rid, r['ext'], r['path'], 'exists', os.path.exists(r['path']) if r['path'] else '-')
c.close()
