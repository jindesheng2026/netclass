# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (70467,152167,1059519,1100054):
    r=db.execute("SELECT id,resource_id,images,stem,options,answer FROM questions WHERE id=?",(q,)).fetchone()
    rp=db.execute("SELECT path FROM resources WHERE id=?",(r[1],)).fetchone()
    print("="*70)
    print(f"#{q} rid={r[1]} ans={r[4]!r}")
    print(" IMG:",r[2])
    print(" STEM:",(r[3] or '')[:100])
    p=rp[0]
    z=zipfile.ZipFile(p)
    media=[n for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')]
    ext=collections.Counter(n.lower().rsplit('.',1)[-1] for n in media) if (collections:=__import__('collections')) else None
    print(" 源media",len(media),dict(ext))
db.close()
