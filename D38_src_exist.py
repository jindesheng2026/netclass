# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (2092222,2141302,2105588,1873941,1868851):
    r=con.execute('select resource_id,path,ext from questions q left join resources rs on rs.id=q.resource_id where q.id=?',(qid,)).fetchone()
    p=r['path'] or ''
    print(qid,r['resource_id'],'exists=',os.path.exists(p),'|',p)
con.close()
