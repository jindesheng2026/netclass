# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
for qid in (1951844,1950379,1946895,1950388):
    q=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True).execute(
      'SELECT resource_id,images FROM questions WHERE id=?',(qid,)).fetchone()
    im=json.loads(q[1]) if q[1] else []
    print('#%s rid%s'%(qid,q[0]))
    for f in im:
        p=os.path.join(config.DATA_DIR,'media',str(q[0]),f)
        print('   ',f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else '-')
