# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, struct, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,images,qtype,has_answer,stem,options,answer,analysis,txt_bad,pickable FROM questions WHERE txt_reason LIKE '%破图%' ORDER BY id""").fetchall()
def imglist(s):
    try:
        v=json.loads(s); return v if isinstance(v,list) else []
    except Exception: return [x for x in re.split(r'[\s,]+',s) if x]
def png(p):
    b=open(p,'rb').read(26)
    if b[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',b[16:24])
def jpg(p):
    f=open(p,'rb'); f.read(2)
    while True:
        b=f.read(1)
        if not b: break
        if b==b'\xff':
            m=f.read(1)
            if m in (b'\xc0',b'\xc1',b'\xc2',b'\xc3',b'\xc5',b'\xc6',b'\xc7',b'\xc9',b'\xca',b'\xcb',b'\xcd',b'\xce',b'\xcf'):
                f.read(3); h,w=struct.unpack('>HH',f.read(4)); return w,h
            else:
                if not m: break
                l=struct.unpack('>H',f.read(2))[0]; f.seek(l-2,1)
    f.close(); return None
def dims(p):
    ext=p.lower().rsplit('.',1)[-1]
    try:
        if ext=='png': return png(p)
        if ext in ('jpg','jpeg'): return jpg(p)
    except Exception: return None
    return None
bucket=collections.Counter(); detail=[]
for r in rows:
    q,rid,imgs,qt,ha,stem,opts,ans,ana,tb,pk=r
    il=imglist(imgs); classes=[]
    for name in il:
        p=os.path.join(MED,str(rid),name)
        if not os.path.exists(p): classes.append('MISS'); continue
        sz=os.path.getsize(p); ext=name.lower().rsplit('.',1)[-1]
        if ext in ('wmf','emf'): classes.append('WMF'); continue
        d=dims(p)
        if d and (d[0]<=8 or d[1]<=8): classes.append('TINY')
        elif d: classes.append('OK')
        else: classes.append('UNK')
    if 'MISS' in classes: c='MISS'
    elif 'TINY' in classes: c='TINY'
    elif 'WMF' in classes and 'OK' not in classes and 'UNK' not in classes: c='WMF'
    elif 'OK' in classes: c='OK'
    else: c='UNK'
    bucket[c]+=1
    detail.append((q,rid,qt,ha,c,classes,il))
print(bucket)
for d in detail:
    if d[4] in ('OK','MISS','UNK'):
        print("="*60)
        print(f"#{d[0]} rid={d[1]} {d[2]} ha={d[3]} {d[4]} {d[5]}")
db.close()
