# -*- coding: utf-8 -*-
import sys, re, json, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGNAME=re.compile(r'p(\d+)_(\d{3})\.png')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.options,q.images,q.answer from questions q where q.pickable=1 and q.qtype='choice'").fetchall()
    # 先收集每卷所有题里出现过的文件名
    refs=collections.defaultdict(set)
    allrows=c.execute("select resource_id, options, images, answer, analysis, stem from questions").fetchall()
    for rid,op,imgs,an,al,st in allrows:
        for m in re.finditer(r'p\d+_\d{3}(?:_\d+_\d+)?\.png', (op or '')+(imgs or '')+(an or '')+(al or '')+(st or '')):
            refs[rid].add(m.group(0))
    print('卷引用缓存',len(refs))
    ok=[]; fail=[]
    for qid,rid,seq,op,imgs,an in rows:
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
        celem=len(refs[rid]&{fn})
        if os.path.exists(p) and celem<=1 and fn not in (imgs or ''):
            ok.append((qid,rid,seq,emp,arr,fn))
        else:
            fail.append((qid,rid,seq,'cand=%s exist=%s refs=%d'%(fn,os.path.exists(p),celem)))
    print('可回填',len(ok),'| 剩余',len(fail))
    print('不可回填类型',collections.Counter(f[3].split('=')[0] if '=' in f[3] else f[3] for f in fail).most_common())
    for x in ok[:10]: print('  OK',x[0],'r%s s%s'%(x[1],x[2]),x[5])
    for f in fail[:10]: print('  NO',f[0],'r%s s%s'%(f[1],f[2]),f[3])
