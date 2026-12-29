# -*- coding: utf-8 -*-
import os, sys, sqlite3, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
q=con.execute("SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=1845174").fetchone()
print('images:',q['images'])
for fn in ('p731490_p2_1.png','p731490_p12_1.png'):
    p=os.path.join(ROOT,'data','media','731490',fn)
    print(fn,'存在:',os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else '')
con.close()
pdf=q['path']; doc=fitz.open(pdf)
for i,sp in enumerate(doc[:6]):
    t=sp.get_text()
    if 'a' in t and 'b' in t and ('<0' in t.replace(' ','') or '0' in t):
        pix=sp.get_pixmap(dpi=200); pix.save(os.path.join(ROOT,'scratch','D39','hs_stu%d.png'%i))
        print('stu page',i,'saved')
