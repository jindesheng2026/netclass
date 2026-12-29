# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[1868851,2092222,2141302,2105588]
EX={1203066,1202862,1048129,143400,807060}
for qid in ids:
    r=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not r: print('!! 不存在',qid); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    print('='*50, qid, 'rid',r['resource_id'],'qtype',r['qtype'],'guard g/a/m=',g,a,m,'pick',r['pickable'],'img',r['images'])
    print('[stem]',repr(r['stem']))
    print('[opts]',repr(r['options']))
    print('[ans]',repr(r['answer']))
    print('[ana]',repr((r['analysis'] or '')[:300]))
con.close()
