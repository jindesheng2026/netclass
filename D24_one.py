# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (636713,643863,653950,647368):
    r=db.execute("SELECT id,stem,options,answer,analysis,images,has_answer,pickable,txt_reason FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70); print(f"#{r[0]} ans={r[3]} ha={r[6]} imgs={r[5]}")
    print("STEM:",repr(r[1]))
    print("OPTS:",r[2])
    print("ANA:",r[4][:200].replace('\n','|'))
db.close()
