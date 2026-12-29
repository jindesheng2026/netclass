# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MEDIA=os.path.join(ROOT,'data','media')
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (132918,216713,342469,1655429):
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*60,f"#{q} rid{r['resource_id']} [{r['qtype']}] has={r['has_answer']}")
    print(' STEM:',repr((r['stem'] or '')[:120]))
    print(' OPT :',repr((r['options'] or ''))[:160])
    print(' ANS :',repr(r['answer']))
    print(' ANA :',repr((r['analysis'] or '')[:160]))
    print(' IMG :',r['images'])
db.close()
