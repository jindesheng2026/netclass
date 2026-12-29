# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, fitz
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
q=db.execute("SELECT path FROM resources WHERE id=736603").fetchone()
p=q[0]; db.close()
print('exists',os.path.exists(p),p)
doc=fitz.open(p)
print('pages',doc.page_count)
keys=['m + 2','m+2','x+m+2','x−2','x-2','(x + m)']
for i,page in enumerate(doc):
    t=page.get_text()
    if any(k in t for k in ['m + 2','m+2','x−2','x-2']):
        print('='*20,'page',i+1)
        for line in t.splitlines():
            if any(k in line for k in ['m + 2','m+2','x−2','x-2','解','答案','x₁','x₂','= 3','= −1','=-1']):
                print('  ',line.strip())
doc.close()
