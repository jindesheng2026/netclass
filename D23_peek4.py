# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
KEEP=[2202719,2202720,2202721,2202726,2205610,2205612,2205635,2205637,2205651,2205670,2228048,2228049,2229935,2235357,2235361,2235368]
for q in KEEP:
    d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70)
    print(f"#{q} ANS:",(d[1] or '')[:80].replace('\n','|'))
    print(" STEM:",(d[0] or '')[:115].replace('\n','|'))
db.close()
