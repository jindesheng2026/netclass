# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT path FROM resources WHERE id=736603").fetchone()
doc=fitz.open(r[0])
for i,p in enumerate(doc):
    t=p.get_text()
    if i>=18 and ('10．' in t or '10.' in t) and ('+ 𝑏' in t or '𝑏= 0' in t or 'x−2' in t or 'x-2' in t or 'x + 2' in t):
        print('='*15,'解析版 page',i+1)
        lines=t.splitlines()
        show=False
        for line in lines:
            if '10．' in line or '10.' in line: show=True
            if show: print('  ',line.strip())
            if show and ('11．' in line or '11.' in line): break
doc.close(); db.close()
