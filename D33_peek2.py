# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
for Q in (1923123,):
    q=db.execute("SELECT * FROM questions WHERE id=?",(Q,)).fetchone()
    if not q: print(Q,'NOT FOUND'); continue
    flags=[t for t,f in [('EX',Q in EX),('golden',Q in gold),('answers',Q in answ),('manual',Q in mb),('NOTPOOL',not q['pickable'])] if f]
    print('qid',Q,'rid',q['resource_id'],'qt',q['qtype'],'护栏',flags or '-')
    for k in ('stem','options','answer','analysis'):
        print('%s: %s'%(k,(q[k] or '').replace('\n',' / ')))
    r=db.execute("SELECT path,quality,parse_status FROM resources WHERE id=?",(q['resource_id'],)).fetchone()
    print('res:',dict(r) if r else None)
db.close()
