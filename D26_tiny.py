# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, struct, collections, hashlib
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
tiny=[]
for r in rows:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs); ds=[dims(os.path.join(MED,str(rid),n)) for n in il]
    t=[(n,d) for n,d in zip(il,ds) if d and (d[0]<=8 or d[1]<=8)]
    if t: tiny.append(r)
print("TINY",len(tiny))
# 重复分组 stem+answer
g=collections.defaultdict(list)
for r in tiny:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    h=hashlib.md5(re.sub(r'\s','',(stem or '')+'|'+(ans or '')).encode()).hexdigest()
    g[h].append(q)
dups={k:v for k,v in g.items() if len(v)>1}
print("重复组",len(dups))
for k,v in dups.items(): print(" DUP",v)
# 题型/ha
print("题型",collections.Counter(r[3] for r in tiny),"ha",collections.Counter(r[4] for r in tiny))
# 碎图数量 vs 正常图
mix=0; allt=0
for r in tiny:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs); ds=[dims(os.path.join(MED,str(rid),n)) for n in il]
    t=sum(1 for d in ds if d and (d[0]<=8 or d[1]<=8)); ok=sum(1 for d in ds if d and d[0]>8 and d[1]>8)
    if ok: mix+=1
    else: allt+=1
print("纯碎图",allt,"碎+正常混",mix)
db.close()
