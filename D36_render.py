# -*- coding: utf-8 -*-
import os,sys,fitz,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH)
r=c.execute('SELECT path FROM resources WHERE id=27548').fetchone()
doc=fitz.open(r[0])
for i in [11]:
    pg=doc[i]
    pix=pg.get_pixmap(dpi=170)
    out=rf'E:\jin\netclass\scratch\D36\pdf_p{i+1}.png'
    pix.save(out); print(out)
doc.close(); c.close()
