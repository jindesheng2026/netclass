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
        if b[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',b[16:24])
        if b[:3]==b'\xff\xd8\xff':
            f=open(p,'rb'); f.read(2)
            while True:
                bb=f.read(1)
                if not bb: break
                if bb==b'\xff':
                    m=f.read(1)
                    if m in (b'\xc0',b'\xc1',b'\xc2'):
                        f.read(3); h,w=struct.unpack('>HH',f.read(4)); return w,h
                    f.seek(struct.unpack('>H',f.read(2))[0]-2,1)
    except Exception: return None
shown=0
for r in rows:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs); ds=[dims(os.path.join(MED,str(rid),n)) for n in il]
    t=[n for n,d in zip(il,ds) if d and (d[0]<=8 or d[1]<=8)]
    if not t: continue
    instem=sum(1 for n in il if n in (stem or ''))
    print("="*70)
    print(f"#{q} rid={rid} {qt} 碎图{len(t)}/总{len(il)} 碎图在stem引用={instem} ans={str(ans)[:28]!r}")
    print(" STEM:",(stem or '')[:95].replace('\n','|'))
    if opts:
        try:
            o=json.loads(opts)
            print(" OPTS:",[str(x)[:30] for x in o])
        except Exception: print(" OPTS:",str(opts)[:60])
    shown+=1
    if shown>=14: break
db.close()
