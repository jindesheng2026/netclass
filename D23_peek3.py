# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
KEEP=[2177283,2177288,2177292,2177295,2177535,2177542,2177545,2177546,2177549,2177550,2177551,2177654,2178227,2178236,2178237,2178238,2178239,2178675]
for q in KEEP:
    d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70)
    print(f"#{q} ANS:",(d[1] or '')[:90].replace('\n','|'))
    print(" STEM:",(d[0] or '')[:120].replace('\n','|'))
db.close()
