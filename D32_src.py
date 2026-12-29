# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config, textkit
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
r=db.execute("SELECT path FROM resources WHERE id=735756").fetchone()
p=r['path']; print('exists',os.path.exists(p),p)
lines,imgs=textkit.extract_docx(p)
print('lines',len(lines),'imgs',len(imgs))
for i,ln in enumerate(lines):
    if '常州' in ln or ('kb' in ln.lower()) or 'kb' in ln:
        for j in range(max(0,i-2),min(len(lines),i+4)):
            print(j,'|',lines[j])
        print('-'*50)
db.close()
