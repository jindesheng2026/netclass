# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=738283').fetchone()
d=fitz.open(r['path'])
t=d[7].get_text()
for ln in [x.strip() for x in t.splitlines() if x.strip()][:60]: print(ln[:50])
d.close(); con.close()
