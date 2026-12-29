# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=?',(741051,)).fetchone()
doc=fitz.open(r['path'])
for i in [4,6,18,19,21,22]:
    pg=doc[i-1]; pix=pg.get_pixmap(dpi=300); pix.save(os.path.join(ROOT,'scratch','D39',f'c741051_p{i}.png')); print('saved',i)
doc.close(); con.close()
