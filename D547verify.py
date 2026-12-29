# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2268841,2270192,2270292,2268616,2264725,2272022]:
    r=db.execute("SELECT id,answer,analysis,images,has_answer FROM questions WHERE id=?",(q,)).fetchone()
    if not r: print('#%d 已出池 ✓'%q); continue
    print('='*60,f"#{q} has={r['has_answer']} ans={repr(r['answer'])[:40]}")
    print(' ANA:',repr(r['analysis'])[:110]); print(' IMG:',r['images'])
db.close()
