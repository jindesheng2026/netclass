# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (2284074,2284095,2275742):
    r=db.execute('SELECT id,resource_id,qtype,stem,answer FROM questions WHERE id=?',(q,)).fetchone()
    print('='*60,f"#{q} rid{r['resource_id']} [{r['qtype']}] 长{len(r['stem'])}")
    print(' STEM:',repr(r['stem'][:400]))
    print(' ANS :',repr((r['answer'] or '')[:80]))
db.close()
