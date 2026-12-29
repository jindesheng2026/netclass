# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1850049,1842915,2145884,1842914):
    q=con.execute("""SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=?""",(qid,)).fetchone()
    print(qid,'rid',q['resource_id'],'|',q['path'])
con.close()
