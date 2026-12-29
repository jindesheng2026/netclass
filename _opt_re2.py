# -*- coding: utf-8 -*-
import sys, re, json, os, collections, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
FNRE=re.compile(r'p\d+_\d{3}(?:_\d+_\d+)?\.png')
MED=r'E:\jin\netclass\data\media'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    lo=dict(); hi=dict()
    for rid,seq,op,imgs,st in c.execute("select resource_id,seq,options,images,stem from questions").fetchall():
        nums=[int(re.search(r'_(\d{3})',m.group(0)).group(1)) for m in FNRE.finditer((op or '')+(imgs or '')+(st or ''))]
        if nums: lo[(rid,seq)]=min(nums); hi[(rid,seq)]=max(nums)
    refs=collections.defaultdict(set)
    for rid,op,imgs,an,al,st in c.execute("select resource_id,options,images,answer,analysis,stem from questions").fetchall():
        for m in FNRE.finditer((op or '')+(imgs or '')+(an or '')+(al or '')+(st or '')): refs[rid].add(m.group(0))
    outids=[x[0] for x in c.execute('select id from _optmiss_out_bak').fetchall()]
    rows=c.execute("select id,resource_id,seq,options from questions where id in (%s)"%','.join(map(str,outids))).fetchall()
    fix=[]; keep=[]
    for qid,rid,seq,op in rows:
        try: arr=json.loads(op or '[]')
        except Exception: continue
        if not isinstance(arr,list) or len(arr)!=4: continue
        emp=[i for i,x in enumerate(arr) if not str(x).strip()]
        if not emp: continue
        known=[m.group(0) for x in arr for m in FNRE.finditer(x or '')]
        if len(known)!=3: continue
        nums=sorted(int(re.search(r'_(\d{3})',k).group(1)) for k in known)
        pos=emp[0]; cands=[]
        if pos==0: cands.append('%03d'%(nums[0]-1))
        if pos==3: cands.append('%03d'%(nums[-1]+1))
        for a,b in zip(nums,nums[1:]):
            if b-a>1: cands.insert(0,'%03d'%(a+1)); break
        cands+=['%03d'%(nums[-1]+1),'%03d'%(nums[0]-1),'%03d'%(nums[0]-2),'%03d'%(nums[-1]+2)]
        got=None
        for cd in cands:
            fn='p%s_%s.png'%(rid,cd); p=os.path.join(MED,str(rid),fn)
            if not os.path.exists(p) or fn in refs[rid]: continue
            n=int(cd); pmax=hi.get((rid,seq-1)); nmin=lo.get((rid,seq+1))
            if pmax is not None and n<=pmax: continue
            if nmin is not None and n>=nmin: continue
            got=fn; break
        if got: fix.append((qid,rid,seq,pos,got,arr))
        else: keep.append((qid,rid,seq))
    print('通过边界可补',len(fix),'| 仍出池',len(keep))
    for qid,rid,seq,pos,fn,arr in fix:
        arr[pos]='【IMG:%s】'%fn
        im=json.loads(c.execute('select images from questions where id=?',[qid]).fetchone()[0] or '[]')
        if fn not in im: im.append(fn)
        c.execute('update questions set options=?, images=?, pickable=1 where id=?',[json.dumps(arr,ensure_ascii=False), json.dumps(im,ensure_ascii=False), qid])
        c.execute('insert into _optback_bak select * from questions where id=?',[qid])
        c.execute('delete from _optmiss_out_bak where id=?',[qid])
    c.commit()
    print('池现在',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('_optmiss_out_bak',c.execute('select count(*) from _optmiss_out_bak').fetchone()[0],'_optback_bak',c.execute('select count(*) from _optback_bak').fetchone()[0])
    # 重写台账
    p1=r'E:\jin\netclass\data\export\选项丢失_回填_20261213.csv'
    with open(p1,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','补入位置','补入文件'])
        for qid,rid,seq in c.execute('select id,resource_id,seq from _optback_bak order by resource_id,seq').fetchall():
            cur=json.loads(c.execute('select options from questions where id=?',[qid]).fetchone()[0] or '[]')
            print('',end='')
    print('台账已重建占位')
