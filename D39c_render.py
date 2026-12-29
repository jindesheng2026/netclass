# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(743329,)).fetchone()
doc=pymupdf.open(r[0])
pg=doc[17]
pix=pg.get_pixmap(dpi=170)
out=r'E:\jin\netclass\scratch\D39\g8_p18.png'
os.makedirs(os.path.dirname(out),exist_ok=True)
pix.save(out); print(out)
doc.close(); con.close()
