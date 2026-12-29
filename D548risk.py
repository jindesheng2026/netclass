# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2265081,2283832,2283848,2268311]:
    r=db.execute("SELECT id,resource_id,stem,analysis,answer FROM questions WHERE id=?",(q,)).fetchone()
    print('='*70,f"#{q} rid{r['resource_id']} ans={repr(r['answer'])[:40]}")
    print('STEM:',r['stem'])
    print('ANA:',repr((r['analysis'] or '')[:90]))
db.close()
