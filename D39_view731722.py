# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
qids=[1851312,1851319,1851311,1851313,1851314,1851316]
for qid in qids:
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    print('='*70)
    print('qid',qid,'rid',q['resource_id'],'seq',q['seq'],'qtype',q['qtype'],'has',q['has_answer'])
    print('ANS:',repr(q['answer']))
    print('STEM:',q['stem'][:260])
    try:
        opt=json.loads(q['options']) if q['options'] else []
        for i,o in enumerate(opt): print('  opt',i,repr(o[:90]))
    except Exception as e: print('OPT ERR',e,repr(q['options'])[:120])
    print('ANA:',(q['analysis'] or '')[:220])
    print('IMG:',q['images'])
r=con.execute('SELECT id,path,title FROM resources WHERE id=731722').fetchone()
print('RESOURCE:',dict(r) if r else None)
con.close()
