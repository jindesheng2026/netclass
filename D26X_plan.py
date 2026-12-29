# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, json, struct, hashlib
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
md5rids={}
pre=[]
for r in rows:
    qid=int(r['qid']); rid=int(r['rid']); cat=r['cat']
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: pre.append((qid,rid,cat,q,[])); continue
    try: il=json.loads(q['images'] or '[]')
    except: il=IMG_RE.findall(q['images'] or '')
    md=os.path.join(config.MEDIA_DIR,str(rid)); ents=[]
    for fn in il:
        p=os.path.join(md,fn)
        if not os.path.exists(p): ents.append((fn,'NA',None,-1)); continue
        d,ext=dims(p); h=hashlib.md5(open(p,'rb').read()).hexdigest()[:10]
        md5rids.setdefault(h,set()).add(rid); ents.append((fn,d,ext,os.path.getsize(p),h))
    pre.append((qid,rid,cat,q,ents))
PLACEH=set(h for h,s in md5rids.items() if len(s)>=3)
def imgstat(q,ents):
    nr=nb=0
    for e in ents:
        fn,d,ext,sz,h=e
        if ext in ('NA','VEC') or d is None:
            if ext=='NA': nb+=1
            continue
        if min(d)<=8 or h in PLACEH: nb+=1
        else: nr+=1
    return nr,nb

KEEP={1616971,1616994,2102960,2104083,2121281}  # 文字自洽，留档待看图
ids=[p[0] for p in pre]; ph='%s'%','.join('?'*len(ids))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",ids))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",ids))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",ids))
EX={1203066,1202862,1048129,143400,807060}

plan={k:[] for k in ['DEL_SRC','DEL_NOANS','DEL_IMGANS','DEL_FRAG','EDGE_WMF','KEEP']}
for qid,rid,cat,q,ents in pre:
    if q is None: plan['DEL_SRC'].append((qid,rid,cat,'missing')); continue
    if qid in g or qid in an or qid in mb or qid in EX:
        plan['KEEP'].append((qid,rid,cat,'guard_skip')); continue
    nr,nb=imgstat(q,ents); ansimg=bool(IMG_RE.search(q['answer'] or ''))
    if cat in ('SRC_FRAG','DOC_LEGACY','PLACEHOLDER'): act='DEL_SRC'
    elif q['has_answer']==0: act='DEL_NOANS'
    elif ansimg: act='DEL_IMGANS'
    elif nr==0: act='DEL_FRAG'
    elif qid in KEEP: act='KEEP'
    else: act='EDGE_WMF'
    plan[act].append((qid,rid,cat,f'nr={nr}nb={nb}'))

for k,v in plan.items(): print(k,len(v))
print('合计',sum(len(v) for v in plan.values()),'护栏',len(g),len(an),len(mb))
with open(r'E:\jin\netclass\scratch\D26\D26X_处置清单.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','src_cat','action','note'])
    for k,v in plan.items():
        for qid,rid,cat,note in v: w.writerow([qid,rid,cat,k,note])
print('KEEP:',[x[0] for x in plan['KEEP']])
db.close()
