# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.resource_id,r.path,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' GROUP BY q.resource_id""").fetchall()
def png_size(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return ('png',)+struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',0,0)
    return ('other',0,0)
vol_tiny=0; vol_bad=0; tot_tiny=0
for rid,p,ext in rows:
    if ext=='.doc': continue
    try:
        z=zipfile.ZipFile(p)
        media=[n for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')]
        tiny=0
        for n in media:
            b=z.read(n); d=png_size(b)
            if d[0]=='png' and (d[1]<=8 or d[2]<=8): tiny+=1
        if tiny: vol_tiny+=1; tot_tiny+=tiny
    except Exception as ex:
        vol_bad+=1; print("BADZIP",rid,str(ex)[:40])
print("docx卷",len(rows)-sum(1 for r in rows if r[2]=='.doc'),"含源碎片卷",vol_tiny,"源碎片图合计",tot_tiny,"坏zip",vol_bad)
db.close()
