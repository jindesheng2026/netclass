# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
r=db.execute("SELECT path FROM resources WHERE id=736603").fetchone()
doc=fitz.open(r[0])
page=doc[19]  # page 20 解析版
lines=[x.strip() for x in page.get_text().splitlines() if x.strip()]
# 定位 10． 到 11．
si=next(i for i,l in enumerate(lines) if l.startswith('10．') or l.startswith('10.'))
ei=next(i for i,l in enumerate(lines) if l.startswith('11．') or l.startswith('11.'))
block=lines[si:ei]
for i,l in enumerate(block): print(i,repr(l))
doc.close(); db.close()
