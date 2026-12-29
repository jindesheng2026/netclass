# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
q=1247527
for t,f in [('golden_truth','qid'),('answers','question_id'),('manual_block','qid')]:
    n=db.execute(f'SELECT COUNT(*) FROM {t} WHERE {f}=?',(q,)).fetchone()[0]
    print(t,n)
db.close()
