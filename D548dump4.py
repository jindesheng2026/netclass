# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (2268311,2273017):
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*70,f"#{q} rid{r['resource_id']} [{r['qtype']}] has={r['has_answer']}")
    print(' STEM:',repr(r['stem']))
    print(' ANS :',repr(r['answer']),' ANA:',repr(r['analysis'][:200]))
    print(' IMG :',r['images'])
db.close()
