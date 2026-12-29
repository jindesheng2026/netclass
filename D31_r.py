# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT * FROM questions WHERE id=1775339").fetchone()
for t,col in [('golden_truth','qid'),('answers','question_id'),('manual_block','qid')]:
    r=db.execute(f"SELECT COUNT(*) FROM {t} WHERE {col}=?",(1775339,)).fetchone()[0]
    print(t,'命中',r)
r=db.execute("SELECT * FROM resources WHERE id=?",(q['resource_id'],)).fetchone()
if r:
    for k in r.keys(): print('res.%s: %s'%(k,str(r[k])[:220]))
db.close()
