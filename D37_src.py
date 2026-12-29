# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
for qid in (13604,1868851,2136389,2141302,1667008):
    r=con.execute('select q.resource_id,rs.name,rs.path,rs.ext from questions q left join resources rs on rs.id=q.resource_id where q.id=?',(qid,)).fetchone()
    if r:
        p=r['path'] or ''
        print(qid,'rid',r['resource_id'],'ext',r['ext'],'src_exists=',os.path.exists(p))
        print('   ',p)
con.close()
