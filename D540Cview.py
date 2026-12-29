# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
for q in [2272022,2270192,2270292,2264720,2264846]:
    db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*60); print(f"#{q} ans={repr(r['answer'])}")
    print('STEM :',repr(r['stem']))
    print('ANA  :',repr(r['analysis']))
    db.close()
