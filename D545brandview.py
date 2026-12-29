# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
for q in [2267362,2280842,2280862]:
    db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*60); print(f"#{q} rid{r['resource_id']} [{r['qtype']}] ans={repr(r['answer'])}")
    for i,l in enumerate((r['stem'] or '').split('\n')):
        print(f"  {i:2}| {l[:60]}")
    db.close()
