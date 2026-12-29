# -*- coding: utf-8 -*-
import os,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
cols=[r[1] for r in c.execute('PRAGMA table_info(questions)')]
print('QUESTIONS COLS:',cols)
for qid in [153600,152938,1571168,1571427,1571468,144464]:
    q=c.execute('SELECT id,resource_id,qtype,stem,options,answer,analysis,images,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    fl=c.execute('SELECT flag,sev,detail FROM quality_flags WHERE qid=? AND active=1',(qid,)).fetchall()
    print('='*72)
    print(qid,'rid',q['resource_id'],'qtype',q['qtype'],'ha',q['has_answer'],'flags',[(f['flag'],f['sev']) for f in fl])
    print('STEM:',q['stem'])
    print('ANALYSIS:',repr(q['analysis']))
    print('ANSWER:',repr(q['answer']))
    print('IMAGES:',q['images'])
c.close()
