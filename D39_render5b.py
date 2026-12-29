# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
PAGES=[(733078,11,'1683'),(738306,17,'1193'),(737673,5,'6858'),(732902,9,'9452'),(736100,11,'4481')]
for rid,pg,tag in PAGES:
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    d=fitz.open(r['path'])
    pix=d[pg].get_pixmap(dpi=170)
    out=os.path.join(ROOT,'scratch','D39','c%s_p%d_%s.png'%(rid,pg+1,tag))
    pix.save(out); print(out)
    d.close()
con.close()
