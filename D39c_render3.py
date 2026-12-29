# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
for rid in (739808,739369):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=pymupdf.open(r[0]); pg=doc[3]
    pix=pg.get_pixmap(dpi=150); out=fr'E:\jin\netclass\scratch\D39\w_{rid}_p4.png'
    pix.save(out); print(out); doc.close()
con.close()
