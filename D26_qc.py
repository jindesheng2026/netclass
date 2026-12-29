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
def ans_state(a):
    if a is None: return 'NULL'
    t=re.sub(r'【IMG:[^】]*】','',a).strip()
    if not t: return 'IMGONLY'
    if t in ('．','.','。','、',','): return 'PUNCT'
    return 'OK'
for r in rows:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs); ds=[dims(os.path.join(MED,str(rid),n)) for n in il]
    tiny=any(d and (d[0]<=8 or d[1]<=8) for d in ds)
    ast=ans_state(ans)
    nopt=0
    try:
        o=json.loads(opts); nopt=len(o) if isinstance(o,list) else 0
    except Exception: nopt=-1
    flag=''
    if ast in ('IMGONLY','PUNCT','NULL'): flag+=' BADANS'
    if qt=='choice' and nopt!=4: flag+=f' OPTS{nopt}'
    if flag or not tiny:
        print(f"#{q} rid={rid} {qt} ha={ha} tiny={tiny} ans={ast} nopt={nopt}{flag} ans={str(ans)[:30]!r}")
db.close()
