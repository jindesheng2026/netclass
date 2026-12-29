# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
cols=[c[1] for c in db.execute('PRAGMA table_info(resources)').fetchall()]
print('resource cols:',cols)
rids=[743469,743476,743828,743829,743831,743859,743860,743868,743561,744057,743978,744059]
for rid in rids:
    r=db.execute('SELECT * FROM resources WHERE id=?',(rid,)).fetchone()
    if r:
        d=dict(r)
        print(rid, {k:d[k] for k in d if k in ('source','path','file','name','title','src_path','file_path')})
db.close()
