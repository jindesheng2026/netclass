# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,images FROM questions WHERE txt_reason LIKE '%破图%' ORDER BY id""").fetchall()
def imglist(s):
    try:
        v=json.loads(s); return v if isinstance(v,list) else []
    except Exception: return [x for x in re.split(r'[\s,]+',s) if x]
fmt={}
for r in rows:
    q,rid,imgs=r
    for n in imglist(imgs):
        p=os.path.join(MED,str(rid),n)
        if not os.path.exists(p): continue
        b=open(p,'rb').read(16)
        if b[:8]==b'\x89PNG\r\n\x1a\n': k='PNG'
        elif b[:3]==b'\xff\xd8\xff': k='JPEG'
        elif b[:4]==b'\xd7\xcd\xc6\x9a': k='WMF'
        elif b[:2]==b'\x01\x00': k='WMF2'
        else: k='OTHER:'+b[:4].hex()
        ext=n.lower().rsplit('.',1)[-1]
        fmt[(ext,k)]=fmt.get((ext,k),0)+1
for k,v in sorted(fmt.items(),key=lambda x:-x[1]): print(v,k)
# 抽查一张 wmf 文件名但 png 头
for r in rows:
    q,rid,imgs=r
    for n in imglist(imgs):
        p=os.path.join(MED,str(rid),n)
        if os.path.exists(p) and n.lower().endswith('.wmf'):
            b=open(p,'rb').read(16)
            print("sample",q,n,"head",b[:8].hex(),"size",os.path.getsize(p))
            break
    else: continue
    break
db.close()
