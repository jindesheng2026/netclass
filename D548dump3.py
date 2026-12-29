# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (2283832,2283848,2281671):
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*70,f"#{q} rid{r['resource_id']} [{r['qtype']}] has_answer={r['has_answer']}")
    print(' STEM 全文:',repr(r['stem']))
    print(' ANS  :',repr(r['answer']))
    print(' ANA  :',repr(r['analysis']))
    print(' IMG  :',r['images'])
db.close()
