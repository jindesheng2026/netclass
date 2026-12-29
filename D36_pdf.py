# -*- coding: utf-8 -*-
import os,sqlite3,sys,fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
r=c.execute('SELECT path,name FROM resources WHERE id=27548').fetchone()
print('PDF',r['path'],os.path.exists(r['path']))
doc=fitz.open(r['path'])
print('pages',len(doc))
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '阴影' in t or '干果' in t or '因式分解' in t:
        print('--- page',i,'---')
        print(t[:400])
doc.close(); c.close()
