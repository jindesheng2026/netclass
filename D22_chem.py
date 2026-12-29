# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (1600266,1600269,1600270,1600316,1600355,1600436,1295713):
    r=db.execute("SELECT id,stem,answer,analysis,images,has_answer FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70)
    print(f"#{r[0]} ha={r[5]}")
    print(" STEM:",r[1])
    print(" ANS:",r[2])
    print(" ANA:",(r[3] or '')[:200].replace('\n','|'))
db.close()
