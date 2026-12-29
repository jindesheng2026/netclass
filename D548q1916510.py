# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [1916510]:
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    if not r: print(q,'不在库'); continue
    print('='*60,f"#{q} rid{r['resource_id']} [{r['qtype']}] ans={repr(r['answer'])}")
    print('STEM:',r['stem'])
    print('OPTS:',r['options'])
    print('ANA:',repr((r['analysis'] or '')[:120]))
    print('IMG:',r['images'])
db.close()
