# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for qid in (1858333,1860381):
    q=con.execute('SELECT images FROM questions WHERE id=?',(qid,)).fetchone()
    im=json.loads(q[0]) if q[0] else []
    print(qid,im)
    rid=con.execute('SELECT resource_id FROM questions WHERE id=?',(qid,)).fetchone()[0]
    for f in im:
        p=os.path.join(config.DATA_DIR,'media',str(rid),f)
        print('  ',f,os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '-')
con.close()
