# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(737671,)).fetchone()
d=fitz.open(r[0]); pix=d[16].get_pixmap(matrix=fitz.Matrix(2.2,2.2))
out=os.path.join(OUT,'c737671_p17.png'); pix.save(out); print(out); d.close(); con.close()
