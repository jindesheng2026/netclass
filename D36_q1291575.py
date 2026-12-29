# -*- coding: utf-8 -*-
import os,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
qid=1291575
q=c.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
if not q: print('题不存在'); c.close(); sys.exit()
print('rid',q['resource_id'],'qtype',q['qtype'],'ha',q['has_answer'],'pickable',q['pickable'])
for k in ['stem','options','answer','analysis','images','cond_bad','cond_reason','txt_bad','txt_reason','sub','kp']:
    if k in q.keys(): print(k.upper(),':',repr(q[k]))
r=c.execute('SELECT path,name FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
print('RESOURCE:',dict(r) if r else None)
for f in ['golden_truth','answers','manual_block']:
    n=c.execute(f'SELECT count(*) FROM {f} WHERE qid=?',(qid,)).fetchone()[0] if f!='answers' else c.execute('SELECT count(*) FROM answers WHERE question_id=?',(qid,)).fetchone()[0]
    print('护栏',f,n)
c.close()
