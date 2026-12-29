# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, collections, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.resource_id,r.path,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' GROUP BY q.resource_id""").fetchall()
extc=collections.Counter(); wmf_vol=0; png_vol=0; doc_vol=0
vol_media={}
for rid,p,ext in rows:
    if ext=='.doc': doc_vol+=1; continue
    try:
        z=zipfile.ZipFile(p)
        media=[n for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')]
        e=collections.Counter(n.lower().rsplit('.',1)[-1] for n in media)
        extc.update(e)
        if e.get('wmf',0)>0: wmf_vol+=1
        if e.get('png',0)+e.get('jpeg',0)+e.get('jpg',0)>0: png_vol+=1
        vol_media[rid]=(len(media),dict(e))
    except Exception as ex:
        print("ERR",rid,ex)
print("docx 卷",len(vol_media),"含wmf卷",wmf_vol,"含位图卷",png_vol,"doc卷",doc_vol)
print("媒体扩展名合计",extc)
for rid,(n,e) in list(vol_media.items())[:12]:
    print(" ",rid,n,e)
db.close()
