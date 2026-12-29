# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, struct, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
OUT=r'E:\jin\netclass\scratch\D26\D26_分层.csv'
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
catc=collections.Counter(); recs=[]
for r in rows:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs); ds=[dims(os.path.join(MED,str(rid),n)) for n in il]
    tiny=any(d and (d[0]<=8 or d[1]<=8) for d in ds)
    md=min(((d[0],d[1]) for d in ds if d),default=None)
    ast=ans_state(ans)
    if tiny:
        cat='TINY_BROKEN' if ast=='OK' else 'TINY_BADANS'
    else:
        if ha==0: cat='OK_NOANS'
        elif ast in ('IMGONLY','PUNCT','NULL'): cat='OK_IMGANS'
        else: cat='OK_PENDING'
    catc[cat]+=1
    recs.append([q,rid,qt,ha,cat,str(md),len(il),(stem or '').replace('\n',' ')[:160],(ans or '').replace('\n',' ')[:120]])
with open(OUT,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['qid','rid','qt','ha','cat','min_dim','img_n','stem','ans'])
    w.writerows(recs)
print(catc, "总计",len(recs))
print("OUT",OUT)
db.close()
