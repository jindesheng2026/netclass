# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
OUT=r'E:\jin\netclass\scratch\D39'
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(734800,)).fetchone()
d=fitz.open(r[0]); pix=d[3].get_pixmap(matrix=fitz.Matrix(2.2,2.2))
out=os.path.join(OUT,'c734800_p4.png'); pix.save(out); print(out)
# 找广元题
for i,p in enumerate(d):
    t=p.get_text()
    if '广元' in t or ('0,-2' in t and '交点' in t):
        for ln in [x.strip() for x in t.splitlines() if x.strip()]:
            if '广元' in ln or ('交点' in ln and '抛物线' in ln): print('p%d'% (i+1),ln[:44])
d.close(); con.close()
