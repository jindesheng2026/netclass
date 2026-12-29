# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (9886,69608,341306,2195372):
    r=db.execute('SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=?',(q,)).fetchone()
    print('='*60,f"#{q} rid{r['resource_id']}")
    print(' STEM:',repr((r['stem'] or '')[:80]))
    print(' OPT :',repr((r['options'] or ''))[:140])
    print(' ANS :',repr(r['answer']))
    print(' ANA :',repr((r['analysis'] or '')[:180]))
db.close()
