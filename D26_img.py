# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, collections, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,images,qtype,has_answer FROM questions WHERE txt_reason LIKE '%破图%' ORDER BY id""").fetchall()
def imglist(s):
    try:
        v=json.loads(s); return v if isinstance(v,list) else []
    except Exception: return [x for x in re.split(r'[\s,]+',s) if x]
def png_size(p):
    try:
        with open(p,'rb') as f:
            b=f.read(26)
        if b[:8]==b'\x89PNG\r\n\x1a\n':
            w,h=struct.unpack('>II',b[16:24]); return w,h
    except Exception: return None
def jpg_size(p):
    try:
        with open(p,'rb') as f:
            f.read(2); b=f.read(1)
            while b:
                if b==b'\xff':
                    m=f.read(1)
                    if m in (b'\xc0',b'\xc1',b'\xc2'):
                        f.read(3); h,w=struct.unpack('>HH',f.read(4)); return w,h
                    else:
                        l=struct.unpack('>H',f.read(2))[0]; f.seek(l-2,1)
                b=f.read(1)
    except Exception: return None
stat=collections.Counter(); missing=[]; tiny=[]; ok=[]
for r in rows:
    q,rid,imgs,qt,ha=r
    il=imglist(imgs)
    miss=0; small=0; good=0
    for name in il:
        p=os.path.join(MED,str(rid),name)
        if not os.path.exists(p): miss+=1; missing.append((q,rid,name)); continue
        sz=os.path.getsize(p)
        ext=name.lower().rsplit('.',1)[-1]
        dim=png_size(p) if ext=='png' else (jpg_size(p) if ext in('jpg','jpeg') else None)
        w,h=dim if dim else (None,None)
        if dim and (w<=8 or h<=8): small+=1; tiny.append((q,rid,name,w,h))
        elif sz<200: small+=1; tiny.append((q,rid,name,sz,'bytes'))
        else: good+=1
    if miss: stat['缺文件']+=1
    elif small: stat['占位碎图']+=1
    else: stat['图在位']+=1
print(stat)
print("缺文件条目",len(missing),"占位碎图条目",len(tiny))
for x in missing[:15]: print(" MISS",x)
for x in tiny[:15]: print(" TINY",x)
db.close()
