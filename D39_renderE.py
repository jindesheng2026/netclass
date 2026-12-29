# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
JOBS=[(732020,13),(737665,22),(737665,23),(732020,1),(737665,1)]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid,pg in JOBS:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    d=fitz.open(r[0]); pix=d[pg-1].get_pixmap(matrix=fitz.Matrix(2.2,2.2))
    out=os.path.join(OUT,f'c{rid}_p{pg}.png'); pix.save(out); print(out)
    d.close()
con.close()
