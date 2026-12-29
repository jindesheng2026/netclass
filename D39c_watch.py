# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings, json
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in (1916202,2129415,2124430):
    q=con.execute("SELECT q.*,r.path,r.name FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    d=dict(q)
    print('='*72)
    print(qid,'rid',d['resource_id'],'seq',d['seq'],d['qtype'],'ans=',repr(d['answer']))
    print('源:',d['name'])
    print('题干:',(d['stem'] or '')[:150])
    print('解析:',(d['analysis'] or '')[:260])
con.close()
