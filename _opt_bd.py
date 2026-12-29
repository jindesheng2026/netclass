# -*- coding: utf-8 -*-
import sys, re, json, os, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
FNRE=re.compile(r'p\d+_\d{3}(?:_\d+_\d+)?\.png')
MED=r'E:\jin\netclass\data\media'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # 每卷每题的 最小/最大 图编号
    lo=dict(); hi=dict(); seqmap={}
    for rid,seq,op,imgs,an,st in c.execute("select resource_id,seq,options,images,answer,stem from questions where pickable=1 or id in (select id from _optback_bak)").fetchall():
        nums=[int(re.search(r'_(\d{3})',m.group(0)).group(1)) for m in FNRE.finditer((op or '')+(imgs or '')+(st or ''))]
        if nums: lo[(rid,seq)]=min(nums); hi[(rid,seq)]=max(nums)
    bad=[]; good=0
    for qid,rid,seq,op in c.execute("select id,resource_id,seq,options from _optback_bak").fetchall():
        cur=c.execute('select options from questions where id=?',[qid]).fetchone()[0]
        arr=json.loads(cur or '[]')
        ms=[m for x in arr for m in FNRE.finditer(x or '')]
        if not ms: good+=1; continue
        nums=sorted(int(re.search(r'_(\d{3})',m.group(0)).group(1)) for m in ms)
        # 找出新增的那张：与备份原 options 比对
        orig=json.loads(op or '[]')
        newfn=None
        for x in arr:
            for m in FNRE.finditer(x or ''):
                if m.group(0) not in (op or ''): newfn=m.group(0)
        if not newfn: good+=1; continue
        n=int(re.search(r'_(\d{3})',newfn).group(1))
        pmax=hi.get((rid,seq-1)); nmin=lo.get((rid,seq+1))
        ok=True; why=''
        if pmax is not None and n<=pmax: ok=False; why='≤上一题max%d'%pmax
        if nmin is not None and n>=nmin: ok=False; why='≥下一题min%d'%nmin
        if ok: good+=1
        else: bad.append((qid,rid,seq,newfn,why))
    print('边界通过',good,'| 越界',len(bad))
    for b in bad[:15]: print('  BAD',b[0],'r%s s%s'%(b[1],b[2]),b[3],b[4])
    # 27 条待补也校验
    print('---待补27条校验---')
    outids=[x[0] for x in c.execute('select id from _optmiss_out_bak').fetchall()]
    pass
