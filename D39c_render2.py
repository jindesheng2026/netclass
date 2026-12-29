# -*- coding: utf-8 -*-
import os, sys, sqlite3, pymupdf, warnings
warnings.filterwarnings('ignore')
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
jobs=[(741182,39,r'G7_p40'),(732377,11,r'G5_p12'),(732377,10,r'G5_p11')]
for rid,pno,tag in jobs:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=pymupdf.open(r[0]); pg=doc[pno]
    pix=pg.get_pixmap(dpi=170); out=fr'E:\jin\netclass\scratch\D39\{tag}.png'
    pix.save(out); print(out); doc.close()
con.close()
