# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
qids=[2268311,2273017,2281671,2283832,2283848]
for q in qids:
    r=db.execute("SELECT id,resource_id,qtype,stem,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    if not r: print(q,'不在库'); continue
    res=db.execute('SELECT path FROM resources WHERE id=?',(r['resource_id'],)).fetchone()
    print('='*70,f"#{q} rid{r['resource_id']} [{r['qtype']}] ans={repr(r['answer'])}")
    print(' 路径:',res[0] if res else 'NA','存在:',os.path.exists(res[0]) if res else False)
    print(' STEM:',repr((r['stem'] or '')[:90]))
    print(' ANA :',repr((r['analysis'] or '')[:90]))
db.close()
