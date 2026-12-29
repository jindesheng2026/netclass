# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
DEL=[2188500,2188501,1729295,1729296,1729297,1729298,1729300,1729301,1729282,1729307]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
ph=','.join('?'*len(DEL))
for q in DEL:
    logs=db.execute('SELECT code,action,detail,uid,at FROM q_review_log WHERE qid=? ORDER BY at',(q,)).fetchall()
    print('#%d 日志%d'%(q,len(logs)))
    for l in logs: print('   ',l['code'],l['action'],l['uid'],l['detail'][:40])
db.close()
