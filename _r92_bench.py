# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct, time
sys.path.insert(0, r"E:\jin\netclass")
import config
MEDIA=config.MEDIA_DIR
c=sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory=sqlite3.Row
rows=c.execute("select id,resource_id,images from questions where images not in ('[]','') limit 3000").fetchall()
print("rows",len(rows),flush=True)

t0=time.time(); nj=0; nim=0
for r in rows:
    try: im=json.loads(r["images"] or "[]")
    except Exception: continue
    nj+=1; nim+=len(im)
print("json",round(time.time()-t0,2),"sec, imgs",nim,flush=True)

t0=time.time(); ew=0
for r in rows:
    rid=r["resource_id"]
    try: im=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in im:
        root,ext=os.path.splitext(fn); d=os.path.join(MEDIA,str(rid))
        if os.path.exists(os.path.join(d,root+'.wmf')) or os.path.exists(os.path.join(d,root+'.emf')): ew+=1
print("exists wmf",round(time.time()-t0,2),"sec, wmf_objs",ew,flush=True)

def png_head(p):
    try:
        with open(p,'rb') as f: b=f.read(26)
        if b[:8]!=b'\x89PNG\r\n\x1a\n': return (0,0)
        return struct.unpack('>II', b[16:24])
    except Exception: return (0,0)
t0=time.time(); ep=0
for r in rows:
    rid=r["resource_id"]
    try: im=json.loads(r["images"] or "[]")
    except Exception: continue
    for fn in im:
        root,ext=os.path.splitext(fn)
        p=os.path.join(MEDIA,str(rid),root+'.png') if ext!='.png' else os.path.join(MEDIA,str(rid),fn)
        if os.path.exists(p): ep+=1; png_head(p)
print("png head",round(time.time()-t0,2),"sec, png",ep,flush=True)
