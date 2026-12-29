# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
JOBS=[(732074,7),(733079,13),(732182,7)]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid,pg in JOBS:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    d=fitz.open(r[0]); p=d[pg-1]
    pix=p.get_pixmap(matrix=fitz.Matrix(2.2,2.2))
    out=os.path.join(OUT,f'c{rid}_p{pg}.png'); pix.save(out); print(out)
    d.close()
con.close()
