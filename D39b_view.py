# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
print('DB',os.path.exists(config.DB_PATH))
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
qids=[1851315,1851317,1851318,1851320,1851322,2173895]
for qid in qids:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: print('!! 缺失',qid); continue
    print('='*70)
    print('qid',qid,'rid',q['resource_id'],'seq',q['seq'],'qtype',q['qtype'],'has',q['has_answer'])
    print('ANS:',repr(q['answer']))
    print('STEM:',q['stem'][:240])
    try:
        opt=json.loads(q['options']) if q['options'] else []
        for i,o in enumerate(opt): print('  opt',i,repr(o[:80]))
    except Exception as e: print('OPT ERR',e,repr(q['options'])[:100])
    print('ANA:',(q['analysis'] or '')[:200])
    print('IMG:',q['images'])
con.close()
