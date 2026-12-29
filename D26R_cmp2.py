# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct, json, glob
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
def dim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',)
    if b[:4]==b'\xd7\xcd\xc6\x9a': return ('wmf',)
    return ('?',)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (1059519,1100054,1594259):
    r=db.execute("SELECT resource_id,images,stem FROM questions WHERE id=?",(q,)).fetchone()
    rid=r[0]
    print("="*70,f"#{q} rid={rid}")
    print(" 库内images:",r[1])
    d=os.path.join(MED,str(rid))
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            b=open(os.path.join(d,f),'rb').read()
            print("   LIB",f,dim(b),len(b))
    rp=db.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    try:
        z=zipfile.ZipFile(rp[0])
        media=sorted(n for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/'))
        for n in media:
            b=z.read(n); print("   SRC",os.path.basename(n),dim(b),len(b))
    except Exception as e:
        print("  SRC doc",e)
db.close()
