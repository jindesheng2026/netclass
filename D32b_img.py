# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT images FROM questions WHERE id=1731168").fetchone()
imgs=json.loads(q['images'])
media=os.path.join(config.DATA_DIR,'media','735104')
print('media dir',media,'exists',os.path.exists(media))
def png_size(p):
    with open(p,'rb') as f:
        d=f.read(26)
        if d[:8]==b'\x89PNG\r\n\x1a\n':
            w,h=struct.unpack('>II',d[16:24]); return w,h
    return None,None
for im in imgs:
    p=os.path.join(media,im)
    if os.path.exists(p):
        w,h=png_size(p)
        print(im,'%dx%d'%(w,h) if w else '?', os.path.getsize(p),'B')
    else:
        print(im,'MISSING')
db.close()
