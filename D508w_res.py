# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for rid in (738157,737644):
    r=c.execute("SELECT * FROM resources WHERE id=?",(rid,)).fetchone()
    print('='*60,'rid',rid)
    if r:
        for k in r.keys(): print(f'  {k}: {r[k]}')
    else: print('  无 resources 记录')
c.close()
