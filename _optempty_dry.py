# -*- coding: utf-8 -*-
import sys, re, json, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGNAME=re.compile(r'p(\d+)_(\d{3})\.png')
def parse(qid_arr):
    return [IMGNAME.search(x or '') for x in qid_arr]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.options,q.images,q.answer from questions q where q.pickable=1 and q.qtype='choice'").fetchall()
    ok=[]; fail=[]
    for qid,rid,seq,op,imgs,an in rows:
        try: arr=json.loads(op or '[]')
        except Exception: continue
        if not isinstance(arr,list) or not arr: continue
        emp=[i for i,x in enumerate(arr) if not str(x).strip()]
        if not emp: continue
        if len(arr)!=4: fail.append((qid,rid,seq,'n%d'%len(arr),op)); continue
        ms=[IMGNAME.search(x or '') for x in arr]
        known=[m.group(2) for m in ms if m]
        if len(known)!=3: fail.append((qid,rid,seq,'非纯图片选项',op)); continue
        nums=sorted(int(k) for k in known)
        # 缺口候选
        cand=None
        for a,b in zip(nums,nums[1:]):
            if b-a>1: cand='%03d'%(a+1); break
        if cand is None:
            for t in ('%03d'%(nums[-1]+1),'%03d'%(nums[0]-1)):
                if t not in ['%03d'%n for n in nums]: cand=t; break
        fn='p%s_%s.png'%(rid,cand)
        p=os.path.join(r'E:\jin\netclass\data\media',str(rid),fn)
        used = (fn in (imgs or '')) or (fn in (an or ''))
        if os.path.exists(p) and not used: ok.append((qid,rid,seq,emp,arr,fn))
        else: fail.append((qid,rid,seq,'候选%s 存在=%s 已引用=%s'%(fn,os.path.exists(p),used),op))
    print('可回填',len(ok),'| 不可回填',len(fail))
    for x in ok[:12]:
        print('  ',x[0],'r%s s%s emp%s -> %s'%(x[1],x[2],x[3],x[5]),'|',(json.dumps(x[4],ensure_ascii=False))[:110])
    print('--- 不可回填样例 ---')
    for x in fail[:12]: print('  ',x[0],'r%s s%s'%(x[1],x[2]),x[3],'|',(x[4] or '')[:90])
