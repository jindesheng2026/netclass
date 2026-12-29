# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,images,qtype,has_answer,stem,options,answer,analysis FROM questions WHERE txt_reason LIKE '%破图%' ORDER BY id""").fetchall()
def imglist(s):
    try:
        v=json.loads(s); return v if isinstance(v,list) else []
    except Exception: return [x for x in re.split(r'[\s,]+',s) if x]
def dims(p):
    ext=p.lower().rsplit('.',1)[-1]
    try:
        b=open(p,'rb').read(26)
        if b[:8]==b'\x89PNG\r\n\x1a\n':
            w,h=struct.unpack('>II',b[16:24]); return w,h
    except Exception: pass
    return None
good=[]; tiny=[]
for r in rows:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs)
    allok=True
    for name in il:
        p=os.path.join(MED,str(rid),name)
        if not os.path.exists(p): allok=False; break
        d=dims(p)
        if d and (d[0]<=8 or d[1]<=8): allok=False
    (good if allok else tiny).append(r)
print("在位",len(good),"碎图",len(tiny))
for r in good:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs); ds=[dims(os.path.join(MED,str(rid),n)) for n in il]
    print("="*70)
    print(f"#{q} rid={rid} {qt} ha={ha} ans={str(ans)[:30]!r} dims={ds}")
    print(" STEM:",(stem or '')[:90].replace('\n','|'))
db.close()
