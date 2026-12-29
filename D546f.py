# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [1040490,1042131,1739416]:
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*55,f"#{q} rid{r['resource_id']} [{r['qtype']}] ans={repr(r['answer'])}")
    print('ANA:',repr((r['analysis'] or '')[:160]))
db.close()
