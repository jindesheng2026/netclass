# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [628804,2276905,2277044]:
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*55,f"#{q} rid{r['resource_id']} [{r['qtype']}] ans={repr(r['answer'])} 中文={len(re.findall(r'[一-龥]',r['stem'] or ''))}")
    for i,l in enumerate((r['stem'] or '').split('\n')): print(f"  {i:2}| {l[:60]}")
db.close()
