# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, json, struct, hashlib
from collections import defaultdict, Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
rows=[]
with open(r'E:\jin\netclass\scratch\D26\D26R_回源分层.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(r)
IMG_RE=__import__('re').compile(r'【IMG:([^】]+)】')

def dims(p):
    ext=os.path.splitext(p)[1].lower()
    if ext in ('.wmf','.emf'): return None,'VEC'
    b=open(p,'rb').read()
    if b[:8]==b'\x89PNG\r\n\x1a\n':
        w,h=struct.unpack('>II',b[16:24]); return (w,h),'png'
    i=2
    while i<len(b):
        if b[i]!=0xFF: i+=1; continue
        m=b[i+1]
        if m in (0xC0,0xC1,0xC2,0xC3):
            h,w=struct.unpack('>HH',b[i+5:i+9]); return (w,h),'jpg'
        if m in (0xD8,0xD9) or 0xD0<=m<=0xD7: i+=2; continue
        ln=struct.unpack('>H',b[i+2:i+4])[0]; i+=2+ln
    return None,'?'

# 先算 md5 -> rid 集合
md5rids=defaultdict(set)
recs=[]
for r in rows:
    qid=int(r['qid']); rid=int(r['rid']); cat=r['cat']
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: recs.append((qid,rid,cat,None)); continue
    try: ilist=json.loads(q['images'] or '[]')
    except: ilist=IMG_RE.findall(q['images'] or '')
    md=os.path.join(config.MEDIA_DIR,str(rid))
    ents=[]
    for fn in ilist:
        p=os.path.join(md,fn)
        if not os.path.exists(p): ents.append((fn,'NA',None,-1,'NA')); continue
        d,ext=dims(p); h=hashlib.md5(open(p,'rb').read()).hexdigest()[:10]
        md5rids[h].add(rid); ents.append((fn,d,ext,os.path.getsize(p),h))
    recs.append((qid,rid,cat,q,ents))

# 占位指纹：跨rid>=3 或 已知固定占位md5
PLACEH=set(h for h,s in md5rids.items() if len(s)>=3)
print('跨rid>=3 占位指纹数:',len(PLACEH))

def verdict(q,ents):
    n_real=n_bad=n_vec=n_na=0
    bad_detail=[]
    for fn,d,ext,sz,h in ents:
        if ext=='NA': n_na+=1; bad_detail.append(fn+':NA'); continue
        if ext=='VEC': n_vec+=1; continue
        if d is None: n_bad+=1; bad_detail.append(fn+':?'); continue
        short=min(d)
        if short<=8: n_bad+=1; bad_detail.append(f'{fn}:{d[0]}x{d[1]}碎')
        elif h in PLACEH: n_bad+=1; bad_detail.append(f'{fn}:{d[0]}x{d[1]}占位{sz}B')
        else: n_real+=1
    ans=q['answer'] or ''; an=IMG_RE.findall(ans)
    ha=q['has_answer']; anl=len((q['analysis'] or '').strip())
    return n_real,n_bad,n_vec,n_na,bool(an),ha,anl,bad_detail

buck=Counter(); detail=[]
for qid,rid,cat,q,ents in recs:
    if q is None:
        buck['MISSING']+=1; detail.append((qid,rid,cat,'MISSING','','','','')); continue
    nr,nb,nv,nna,ansimg,ha,anl,bd=verdict(q,ents)
    if ha==0: v='DEL_NOANS'
    elif ansimg: v='DEL_IMGANS'
    elif nr==0 and nb>0: v='DEL_FRAG'
    elif nr>0 and ha==1 and not ansimg and anl>0: v='MAYBE_FIX'
    elif nr>0: v='OK_IMG_PENDING'
    else: v='OTHER'
    buck[v]+=1
    detail.append((qid,rid,cat,v,f'real={nr}bad={nb}vec={nv}na={nna}',f'ha={ha}ansimg={ansimg}anl={anl}','; '.join(bd)[:120]))

print('\n== 分类 ==',dict(buck))
print('\n== MAYBE_FIX / OK_IMG_PENDING（图在位、有答案，待看图）==')
for d in detail:
    if d[3] in ('MAYBE_FIX','OK_IMG_PENDING'): print(d[0],d[1],d[2],d[3],d[4],d[5])
print('\n== 其余明细 ==')
for d in detail:
    if d[3] not in ('MAYBE_FIX','OK_IMG_PENDING'): print(d[0],d[1],d[2],d[3],d[4],d[5],'|',d[6])
db.close()
