# -*- coding: utf-8 -*-
import os,sys,sqlite3,json,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (1916510,2185186):
    r=db.execute("SELECT id,resource_id,stem,options,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    print('='*60,f"#{q} rid{r['resource_id']}")
    for fld in ('stem','options','analysis'):
        v=r[fld] or ''
        refs=re.findall(r'【IMG:[^】]+】',v)
        if refs: print(f'  {fld} 残留引用:',refs)
    print('  images:',r['images'])
db.close()
