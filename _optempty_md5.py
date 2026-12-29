# -*- coding: utf-8 -*-
import sys, re, json, os, collections, hashlib
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGNAME=re.compile(r'p(\d+)_(\d{3})\.png')
def md5(p):
    try:
        return hashlib.md5(open(p,'rb').read()).hexdigest()
    except Exception: return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.options,q.images,q.answer,q.analysis from questions q where q.pickable=1 and q.qtype='choice'").fetchall()
    ok=[]; fail=[]
    for qid,rid,seq,op,imgs,an,al in rows:
        try: arr=json.loads(op or '[]')
        except Exception: continue
        if not isinstance(arr,list) or not arr: continue
        emp=[i for i,x in enumerate(arr) if not str(x).strip()]
        if not emp or len(arr)!=4: 
            if emp: fail.append((qid,rid,seq,'n%d'%len(arr),''))
            continue
        ms=[IMGNAME.search(x or '') for x in arr]
        known=[m.group(2) for m in ms if m]
        if len(known)!=3: fail.append((qid,rid,seq,'非纯图片','')); continue
        nums=sorted(int(k) for k in known); cand=None
        for a,b in zip(nums,nums[1:]):
            if b-a>1: cand='%03d'%(a+1); break
        if cand is None:
            for t in ('%03d'%(nums[-1]+1),'%03d'%(nums[0]-1)):
                if int(t) not in nums: cand=t; break
        fn='p%s_%s.png'%(rid,cand)
        p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
        if not os.path.exists(p): fail.append((qid,rid,seq,'候选缺文件',fn)); continue
        h=md5(p)
        ah=set()
        for m in re.finditer(r'p\d+_\d{3}(?:_\d+_\d+)?\.png', al or ''):
            ap=os.path.join(r'E:\jin\netclass\data\media',str(rid),m.group(0))
            x=md5(ap)
            if x: ah.add(x)
        if h in ah: ok.append((qid,rid,seq,emp,arr,fn))
        else: fail.append((qid,rid,seq,'md5未命中解析',fn))
    print('高置信回填',len(ok),'| 待出池',len(fail))
    print(collections.Counter(f[3] for f in fail).most_common())
    for x in ok[:8]: print('  OK',x[0],'r%s s%s'%(x[1],x[2]),x[5])
