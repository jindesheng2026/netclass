# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
for qid in (1729264,1729288,2181974):
    q=db.execute("SELECT id,resource_id,pickable,txt_bad,stem,answer FROM questions WHERE id=?",(qid,)).fetchone()
    if q: print(qid,'rid',q['resource_id'],'pick',q['pickable'],'bad',q['txt_bad'],'ans',q['answer'],'|',(q['stem'] or '')[:70])
    else: print(qid,'MISSING')
print('---基线---')
for k,sql in [('total',"SELECT COUNT(*) FROM questions"),('txt_bad',"SELECT COUNT(*) FROM questions WHERE txt_bad=1"),
               ('pool',"SELECT COUNT(*) FROM questions WHERE pickable=1"),('golden',"SELECT COUNT(*) FROM golden_truth"),
               ('answers',"SELECT COUNT(DISTINCT question_id) FROM answers"),('manual',"SELECT COUNT(*) FROM manual_block")]:
    print(k,db.execute(sql).fetchone()[0])
db.close()
