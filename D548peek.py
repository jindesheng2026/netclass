# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2261989,2260439]:
    r=db.execute("SELECT id,resource_id,stem,analysis,answer FROM questions WHERE id=?",(q,)).fetchone()
    print('='*70,f"#{q} rid{r['resource_id']} 题长{len(r['stem'] or '')}")
    print('ANS:',repr(r['answer']),' ANA:',repr((r['analysis'] or '')[:60]))
    print('STEM 前 600:'); print((r['stem'] or '')[:600])
    print('...STEM 后 300:'); print((r['stem'] or '')[-300:])
db.close()
