# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for rid in [740915,740988,741051,743247,743248,743371,743372]:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    if not r: continue
    doc=fitz.open(r['path']); print(rid,'页数',len(doc),r['path'][-45:]); doc.close()
con.close()
