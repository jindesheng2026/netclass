# -*- coding: utf-8 -*-
import sys, re, json, os, collections, hashlib
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGNAME=re.compile(r'p\d+_\d{3}\.png')
FNRE=re.compile(r'p\d+_\d{3}(?:_\d+_\d+)?\.png')
MED=r'E:\jin\netclass\data\media'
def md5(p):
    try: return hashlib.md5(open(p,'rb').read()).hexdigest()
    except Exception: return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    refs=collections.defaultdict(set)
    for rid,op,imgs,an,al,st in c.execute("select resource_id,options,images,answer,analysis,stem from questions").fetchall():
        for m in FNRE.finditer((op or '')+(imgs or '')+(an or '')+(al or '')+(st or '')):
            refs[rid].add(m.group(0))
    outids=[x[0] for x in c.execute('select id from _optmiss_out_bak').fetchall()]
    rows=c.execute("select q.id,q.resource_id,q.seq,q.options,q.images,q.analysis from questions q where q.id in (%s)"%','.join(map(str,outids))).fetchall()
    fix=[]; keep=[]
    for qid,rid,seq,op,imgs,al in rows:
        try: arr=json.loads(op or '[]')
        except Exception: continue
        if not isinstance(arr,list) or len(arr)!=4: keep.append((qid,rid,seq,'选项非4')); continue
        emp=[i for i,x in enumerate(arr) if not str(x).strip()]
        if not emp: fix.append((qid,rid,seq,'已非空',None)); continue
        ms=[IMGNAME.search(x or '') for x in arr]
        known=[m.group(0) for m in ms if m]
        if len(known)!=3: keep.append((qid,rid,seq,'非纯图片')); continue
        nums=sorted(int(re.search(r'_(\d{3})',k).group(1)) for k in known)
        pos=emp[0]; cands=[]
        hole=None
        for a,b in zip(nums,nums[1:]):
            if b-a>1: hole='%03d'%(a+1); break
        if pos==0: cands.append('%03d'%(nums[0]-1))
        if pos==3: cands.append('%03d'%(nums[-1]+1))
        if hole: cands.append(hole)
        cands+=['%03d'%(nums[-1]+1),'%03d'%(nums[0]-1),'%03d'%(nums[0]-2),'%03d'%(nums[-1]+2)]
        got=None
        for cd in cands:
            fn='p%s_%s.png'%(rid,cd)
            p=os.path.join(MED,str(rid),fn)
            if os.path.exists(p) and fn not in refs[rid]: got=fn; break
        if got: fix.append((qid,rid,seq,pos,got,arr))
        else: keep.append((qid,rid,seq,'无可用候选'))
    print('可补',len(fix),'| 仍出池',len(keep))
    print(collections.Counter(k[3] for k in keep).most_common())
    for x in fix[:10]: print('  FIX',x[0],'r%s s%s'%(x[1],x[2]),'pos%s'%x[3],x[4])
    for k in keep[:6]: print('  KEEP',k[0],k[1],k[2],k[3])

