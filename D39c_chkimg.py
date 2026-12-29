# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1879457,1881144,1947007,2090702,2135522):
    q=con.execute('SELECT resource_id,images FROM questions WHERE id=?',(qid,)).fetchone()
    print(qid,'rid',q['resource_id'],'imgs',json.loads(q['images']) if q['images'] else [])
con.close()
