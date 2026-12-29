# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1868851,2092222):
    r=con.execute('select * from questions where id=?',(qid,)).fetchone()
    print('='*40,qid)
    print('[stem]',repr(r['stem']))
    print('[ans]',repr(r['answer']))
    print('[img]',r['images'])
    print('[ana]',repr(r['analysis']))
con.close()
