# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,stem,answer,analysis FROM questions WHERE txt_reason LIKE '%选项空壳%' ORDER BY id""").fetchall()
for r in rows[:14]:
    print("="*70)
    print(f"#{r[0]} ans={r[2]!r}")
    print(" STEM:",repr(r[1]))
db.close()
