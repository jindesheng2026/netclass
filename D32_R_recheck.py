# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
R=[1266571,2180546,1730499,1730500,1738384,1756071,1738390,1738918,1700119,1701999,1084225]
for qid in R:
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print('#%d NOT FOUND'%qid); continue
    flags=[t for t,f in [('EX',qid in EX),('gold',qid in gold),('ans',qid in answ),('mb',qid in mb)] if f]
    print('='*60)
    print('#%d rid%s qt=%s pick=%s 护栏=%s'%(qid,q['resource_id'],q['qtype'],q['pickable'],flags or '-'))
    print('ANS:',repr(q['answer']))
    print('STEM:',repr(q['stem']))
    print('ANA:',repr((q['analysis'] or '')[:200]))
db.close()
