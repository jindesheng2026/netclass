# -*- coding: utf-8 -*-
import sys, re, json, os, collections, hashlib, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
IMGNAME=re.compile(r'p(\d+)_(\d{3})\.png')
FNRE=re.compile(r'p\d+_\d{3}(?:_\d+_\d+)?\.png')
def md5(p):
    try: return hashlib.md5(open(p,'rb').read()).hexdigest()
    except Exception: return None
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
MED=r'E:\jin\netclass\data\media'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    refs=collections.defaultdict(set)
    for rid,op,imgs,an,al,st in c.execute("select resource_id,options,images,answer,analysis,stem from questions").fetchall():
        for m in FNRE.finditer((op or '')+(imgs or '')+(an or '')+(al or '')+(st or '')):
            refs[rid].add(m.group(0))
    rows=c.execute("select q.id,q.resource_id,q.seq,q.options,q.images,q.answer,q.analysis,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.qtype='choice'").fetchall()
    back=[]; out=[]
    for qid,rid,seq,op,imgs,an,al,name in rows:
        try: arr=json.loads(op or '[]')
        except Exception: continue
        if not isinstance(arr,list) or not arr: continue
        emp=[i for i,x in enumerate(arr) if not str(x).strip()]
        if not emp: continue
        if len(arr)!=4: out.append((qid,rid,seq,'选项数 %d'%len(arr),name)); continue
        ms=[IMGNAME.search(x or '') for x in arr]
        known=[m.group(2) for m in ms if m]
        if len(known)!=3: out.append((qid,rid,seq,'非纯图片选项',name)); continue
        nums=sorted(int(k) for k in known); cand=None
        for a,b in zip(nums,nums[1:]):
            if b-a>1: cand='%03d'%(a+1); break
        if cand is None:
            for t in ('%03d'%(nums[-1]+1),'%03d'%(nums[0]-1)):
                if int(t) not in nums: cand=t; break
        fn='p%s_%s.png'%(rid,cand)
        p=os.path.join(MED,str(rid),fn)
        if not os.path.exists(p): out.append((qid,rid,seq,'候选图缺失 %s'%fn,name)); continue
        h=md5(p)
        ah={md5(os.path.join(MED,str(rid),m.group(0))) for m in FNRE.finditer(al or '')}
        if h in ah: back.append((qid,rid,seq,emp[0],arr,fn,'md5命中解析',name))
        elif fn not in refs[rid]: back.append((qid,rid,seq,emp[0],arr,fn,'孤儿图',name))
        else: out.append((qid,rid,seq,'图已被同卷引用 %s'%fn,name))
    print('回填 %d | 出池 %d'%(len(back),len(out)))
    ex=c.execute("select count(*) from sqlite_master where type='table' and name='_optback_bak'").fetchone()[0]
    if not ex: c.execute('create table _optback_bak as select * from questions where 0')
    ex2=c.execute("select count(*) from sqlite_master where type='table' and name='_optmiss_out_bak'").fetchone()[0]
    if not ex2: c.execute('create table _optmiss_out_bak as select * from questions where 0')
    for qid,rid,seq,pos,arr,fn,how,name in back:
        c.execute('insert into _optback_bak select * from questions where id=?',[qid])
        arr[pos]='【IMG:%s】'%fn
        im=json.loads(c.execute('select images from questions where id=?',[qid]).fetchone()[0] or '[]')
        if fn not in im: im.append(fn)
        c.execute('update questions set options=?, images=? where id=?',[json.dumps(arr,ensure_ascii=False), json.dumps(im,ensure_ascii=False), qid])
    before=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    for qid,rid,seq,why,name in out:
        c.execute('insert into _optmiss_out_bak select * from questions where id=?',[qid])
        c.execute('update questions set pickable=0 where id=?',[qid])
    c.commit()
    after=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    print('池 %d -> %d | 回填备份 %d | 出池备份 %d'%(before,after,c.execute('select count(*) from _optback_bak').fetchone()[0],c.execute('select count(*) from _optmiss_out_bak').fetchone()[0]))
    p1=r'E:\jin\netclass\data\export\选项丢失_回填_20261213.csv'
    with open(p1,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','补入位置','补入文件','依据','卷名'])
        for x in sorted(back,key=lambda y:(y[1],y[2])): w.writerow([x[0],x[1],x[2],'ABCD'[x[3]],x[5],x[6],clean(x[7])])
    p2=r'E:\jin\netclass\data\export\选项丢失_出池_20261213.csv'
    with open(p2,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','原因','卷名'])
        for x in sorted(out,key=lambda y:(y[1],y[2])): w.writerow([x[0],x[1],x[2],clean(x[3]),clean(x[4])])
    print('台账',p1,'|',p2)
