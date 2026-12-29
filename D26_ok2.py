# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, struct, hashlib, collections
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
ok=[]
for r in rows:
    q,rid,imgs,qt,ha,stem,opts,ans,ana=r
    il=imglist(imgs); ds=[dims(os.path.join(MED,str(rid),n)) for n in il]
    if any(d and (d[0]<=8 or d[1]<=8) for d in ds): continue
    noana=not(ana and ana.strip())
    h=hashlib.md5(re.sub(r'\s','',(stem or '')+'|'+(opts or '')+'|'+(ans or '')).encode()).hexdigest()
    ok.append((q,rid,qt,ha,noana,h,len(il),(stem or '')[:40]))
g=collections.defaultdict(list)
for x in ok: g[x[5]].append(x[0])
print("=== 缺答案 ===")
for x in ok:
    if x[3]==0: print(x[:6])
print("=== 重复组 ===")
for k,v in g.items():
    if len(v)>1: print(v)
print("=== 待看图(ha1,有解析,非重复) ===")
dupids={i for v in g.values() if len(v)>1 for i in v}
for x in ok:
    if x[3]==1 and not x[4] and x[0] not in dupids:
        print(f"#{x[0]} rid={x[1]} {x[2]} 图{x[6]} {x[7]}")
db.close()
