# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=738283').fetchone()
d=fitz.open(r['path'])
for pg,tag in [(7,'ana')]:
    pix=d[pg].get_pixmap(dpi=180)
    out=os.path.join(ROOT,'scratch','D39','c738283_p%d_%s.png'%(pg+1,tag))
    pix.save(out); print(out)
d.close(); con.close()
