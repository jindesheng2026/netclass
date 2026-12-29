# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2260407,2260410,2260657,2260439,2260508]:
    r=db.execute('SELECT * FROM questions WHERE id=?',(q,)).fetchone()
    print('='*70)
    print(f"#{r['id']} rid{r['resource_id']} [{r['qtype']}] ha={r['has_answer']}")
    print('STEM:',repr(r['stem']))
    print('ANS :',repr(r['answer']))
    print('ANA :',repr(r['analysis']))
    print('OPT :',repr(r['options']))
    print('IMG :',r['images'])
db.close()
