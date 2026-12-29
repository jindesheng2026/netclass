# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT path FROM resources WHERE id=736603").fetchone()
doc=fitz.open(r[0])
for i,p in enumerate(doc):
    t=p.get_text()
    if ('解是' in t or '的解' in t) and ('m' in t.lower() or 'm' in t):
        print('='*15,'page',i+1)
        for line in t.splitlines():
            if line.strip(): print('  ',line.strip())
doc.close(); db.close()
