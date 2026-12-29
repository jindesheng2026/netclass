# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (626387,632612,633215,1574682,1583407,1607196,1607400,1621371,1985516):
    r=db.execute("SELECT id,stem,options,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70)
    print(f"#{r[0]} ans={r[3]!r}")
    print(" STEM:",r[1])
    print(" ANA:",(r[4] or '')[:80].replace('\n','|'))
db.close()
