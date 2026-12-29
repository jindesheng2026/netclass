# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(738455,)).fetchone()
d=fitz.open(r[0])
for pg in (1,8):
    pix=d[pg-1].get_pixmap(matrix=fitz.Matrix(2.2,2.2))
    out=os.path.join(OUT,f'c738455_p{pg}.png'); pix.save(out); print(out)
d.close()
# 库内题干/图
q=con.execute('SELECT stem,options,images,answer FROM questions WHERE id=?',(1964791,)).fetchone()
print('STEM',q[0]); print('OPTS',q[1]); print('IMG',q[2],'ANS',q[3])
con.close()
