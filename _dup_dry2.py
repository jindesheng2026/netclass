# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
def norm(s):
    s=re.sub(r'【IMG:[^】]*】','',s or '')
    return re.sub(r'\s+','',s)
def leak(stem,ans):
    if not ans: return False
    a=norm(ans)
    if len(a)<2: return False
    s=norm(stem)
    i=s.rfind(a)
    if i<0: return False
    return bool(re.search(r'(为|是|等于|=|：|:)$',s[max(0,i-8):i]))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select resource_id,seq,stem,answer,analysis,id from questions where pickable=1").fetchall()
    g=collections.defaultdict(list)
    for rid,seq,st,an,al,qid in rows:
        n=norm(st)
        if len(n)<8: continue
        g[(rid,n[:80])].append(dict(id=qid,seq=seq,ans=an or '',al=al or '',leak=leak(st or '',an or '')))
    dups={k:v for k,v in g.items() if len(v)>1}
    print('重复组',len(dups),'多余',sum(len(v)-1 for v in dups.values()))
    st=collections.Counter(); plan=[]
    for k,v in dups.items():
        clean=[x for x in v if not x['leak']] or v
        keep=min(clean,key=lambda x:x['seq'])
        rest=[x for x in v if x['id']!=keep['id']]
        fa=(not keep['ans']) and any(x['ans'] for x in rest)
        fl=(not keep['al']) and any(x['al'] for x in rest)
        has=any(x['ans'] or x['al'] for x in rest)
        st['合并:补答案' if fa else ('合并:补解析' if fl else ('仅去重' if has else '仅出池(无内容可并)'))]+=1
        plan.append((k[0],keep,rest,fa,fl))
    for k2,n2 in st.items(): print('  ',k2,n2)
    print('出池条数',sum(len(p[2]) for p in plan))
    print('--- 样本10 ---')
    for rid,keep,rest,fa,fl in plan[:10]:
        print(' rid',rid,'keep',keep['id'],'s%s'%keep['seq'],'补答',fa,'补析',fl,'| out',[(x['seq'],x['id']) for x in rest])
    print('--- 735892 ---')
    tot=0
    for rid,keep,rest,fa,fl in plan:
        if rid==735892:
            tot+=1
            if tot<=6 or fa or fl: print('  keep',keep['id'],'s%s'%keep['seq'],'补答',fa,'补析',fl,'out',[(x['seq'],x['id']) for x in rest])
    print('  组数',tot)
