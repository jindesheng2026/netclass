# -*- coding: utf-8 -*-
import sys, re, json, os, collections, hashlib
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGNAME=re.compile(r'p(\d+)_(\d{3})\.png')
FNRE=re.compile(r'p\d+_\d{3}(?:_\d+_\d+)?\.png')
def md5(p):
    try: return hashlib.md5(open(p,'rb').read()).hexdigest()
    except Exception: return None
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    refs=collections.defaultdict(set)
    for rid,op,imgs,an,al,st in c.execute("select resource_id,options,images,answer,analysis,stem from questions").fetchall():
        for m in FNRE.finditer((op or '')+(imgs or '')+(an or '')+(al or '')+(st or '')):
            refs[rid].add(m.group(0))
    rows=c.execute("select q.id,q.resource_id,q.seq,q.options,q.images,q.answer,q.analysis from questions q where q.pickable=1 and q.qtype='choice'").fetchall()
    md5ok=[]; orphan=[]; fail=[]
    for qid,rid,seq,op,imgs,an,al in rows:
        try: arr=json.loads(op or '[]')
        except Exception: continue
        if not isinstance(arr,list) or not arr: continue
        emp=[i for i,x in enumerate(arr) if not str(x).strip()]
        if not emp: continue
        if len(arr)!=4: fail.append((qid,rid,seq,'n%d'%len(arr))); continue
        ms=[IMGNAME.search(x or '') for x in arr]
        known=[m.group(2) for m in ms if m]
        if len(known)!=3: fail.append((qid,rid,seq,'非纯图片')); continue
        nums=sorted(int(k) for k in known); cand=None
        for a,b in zip(nums,nums[1:]):
            if b-a>1: cand='%03d'%(a+1); break
        if cand is None:
            for t in ('%03d'%(nums[-1]+1),'%03d'%(nums[0]-1)):
                if int(t) not in nums: cand=t; break
        fn='p%s_%s.png'%(rid,cand)
        p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
        if not os.path.exists(p): fail.append((qid,rid,seq,'候选缺文件')); continue
        h=md5(p)
        ah={md5(os.path.join(r'E:\jin\netclass\data\media',str(rid),m.group(0))) for m in FNRE.finditer(al or '')}
        if h in ah: md5ok.append((qid,rid,seq,emp,arr,fn))
        elif fn not in refs[rid]: orphan.append((qid,rid,seq,emp,arr,fn))
        else: fail.append((qid,rid,seq,'图已被同卷引用'))
    print('md5命中 %d | 孤儿图 %d | 待出池 %d'%(len(md5ok),len(orphan),len(fail)))
    print('待出池构成',collections.Counter(f[3] for f in fail).most_common())
    print('1253125 在 md5?',sum(1 for x in md5ok if x[0]==1253125),'在孤儿?',sum(1 for x in orphan if x[0]==1253125))
    for x in orphan[:10]: print('  孤儿',x[0],'r%s s%s'%(x[1],x[2]),x[5])
    for f in fail[:8]: print('  NO',f[0],'r%s s%s'%(f[1],f[2]),f[3])
