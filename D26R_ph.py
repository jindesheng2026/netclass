# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, zipfile, re, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (1583773,1583788,1595200,1595616):
    r=db.execute("SELECT resource_id,images,stem,options,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    rid=r[0]
    rp=db.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    z=zipfile.ZipFile(rp[0])
    media=[(os.path.basename(n),z.getinfo(n).file_size) for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')]
    print("="*70,f"#{q} rid={rid} 源media={len(media)}")
    print(" STEM:",(r[2] or '')[:90].replace('\n','|'))
    print(" ANS:",str(r[4])[:40])
    print(" 源media:",media)
db.close()
