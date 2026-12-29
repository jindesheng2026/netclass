# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
qid=2228508
q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
print('#%s rid%s qtype=%s ans=%s has=%s'%(qid,q['resource_id'],q['qtype'],repr(q['answer']),q['has_answer']))
print('STEM:',q['stem'])
print('OPTS:',json.loads(q['options']) if q['options'] else [])
print('IMG:',q['images'])
print('ANA:',(q['analysis'] or '')[:200])
for t in ('golden_truth','answers','manual_block'):
    col='question_id' if t=='answers' else 'qid'
    c=con.execute('SELECT count(*) c FROM %s WHERE %s=?'%(t,col),(qid,)).fetchone()['c']
    print('护栏',t,c)
con.close()
