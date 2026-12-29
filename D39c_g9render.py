# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
r=con.execute('SELECT path FROM resources WHERE id=?',(732393,)).fetchone()
doc=pymupdf.open(r[0])
for pno in (39,40,41):
    pg=doc[pno]; pix=pg.get_pixmap(dpi=160)
    out=fr'E:\jin\netclass\scratch\D39\g9_p{pno+1}.png'; os.makedirs(os.path.dirname(out),exist_ok=True)
    pix.save(out); print(out)
doc.close(); con.close()
