# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
ids=[144464,152938,153600,1571168,1571427,1571468]
for qid in ids:
    q=c.execute('SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?',(qid,)).fetchone()
    r=c.execute('SELECT * FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
    print('='*70)
    print('qid',qid,'rid',q['resource_id'])
    if r:
        print('  resource cols:',[k for k in r.keys()])
        for k in r.keys():
            if k in ('path','name','file','title','src','source','filename','dir') or 'path' in k or 'name' in k or 'file' in k:
                print('   ',k,'=',r[k])
    print('  stem:',(q['stem'] or '')[:80])
    print('  answer:',repr((q['answer'] or '')[:60]))
c.close()
