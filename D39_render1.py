# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
def render(rid, pages, tag):
    r=con.execute('SELECT path FROM resources WHERE id=?',(rid,)).fetchone()
    doc=fitz.open(r['path'])
    for i in pages:
        pg=doc[i-1]; pix=pg.get_pixmap(dpi=300)
        out=os.path.join(ROOT,'scratch','D39',f'{tag}_p{i}.png')
        pix.save(out); print('saved',out)
    doc.close()
render(740988,[23],'c740988')
render(740915,[2,11],'c740915')
render(741051,[5,20],'c741051')
con.close()
