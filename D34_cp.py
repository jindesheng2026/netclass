# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT stem,analysis FROM questions WHERE id=1923123").fetchone()
for label,t in [('STEM',r[0]),('ANA',r[1])]:
    print('==',label)
    for m in re.finditer(r'/.{0,3}',t):
        seg=m.group(0)
        print('  ',repr(seg),'前邻',[hex(ord(c)) for c in t[max(0,m.start()-1):m.start()]])
db.close()
