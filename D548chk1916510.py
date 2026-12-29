# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (1916510,):
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    if not r: print(q,'已出池'); continue
    print('='*60,f"#{q} rid{r['resource_id']} [{r['qtype']}] has={r['has_answer']}")
    print(' STEM:',repr(r['stem']))
    print(' OPT :',repr(r['options']))
    print(' ANS :',repr(r['answer'])); print(' ANA :',repr(r['analysis'][:150]))
    print(' IMG :',r['images'])
db.close()
