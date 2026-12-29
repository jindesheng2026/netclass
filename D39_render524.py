# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT path FROM resources WHERE id=738278').fetchone()
d=fitz.open(r['path'])
pix=d[7].get_pixmap(dpi=180)
out=os.path.join(ROOT,'scratch','D39','c738278_p8_ana.png'); pix.save(out); print(out)
d.close(); con.close()
