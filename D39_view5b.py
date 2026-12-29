# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in [1961193,1946858,1881683,1879452,1914481]:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    print('#%s rid%s seq=%s type=%s ans=%s has_ans=%s images=%s'%(
        qid,q['resource_id'],q['seq'],q['qtype'],repr(q['answer']),q['has_answer'],repr(q['images'])))
    print('   opts:',json.loads(q['options']) if q['options'] else [])
con.close()
