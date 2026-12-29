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
        g[(rid,n)].append(dict(id=qid,seq=seq,ans=an or '',al=al or '',leak=leak(st or '',an or ''),ln=len(n)))
    dups={k:v for k,v in g.items() if len(v)>1}
    print('严格重复组',len(dups),'多余',sum(len(v)-1 for v in dups.values()))
    st=collections.Counter(); plan=[]; vols=set()
    for k,v in dups.items():
        vols.add(k[0])
        clean=[x for x in v if not x['leak']] or v
        keep=min(clean,key=lambda x:x['seq'])
        rest=[x for x in v if x['id']!=keep['id']]
        fa=(not keep['ans']) and any(x['ans'] for x in rest)
        fl=(not keep['al']) and any(x['al'] for x in rest)
        has=any(x['ans'] or x['al'] for x in rest)
        st['补答案' if fa else ('补解析' if fl else ('仅去重' if has else '无内容可并'))]+=1
        plan.append((k[0],keep,rest,fa,fl))
    for k2,n2 in st.items(): print('  ',k2,n2)
    print('涉及卷',len(vols),'出池条数',sum(len(p[2]) for p in plan))
    s1=[p for p in plan if p[0]==735892]
    print('735892 组数',len(s1),'出池',sum(len(p[2]) for p in s1))
    print('--- 抽 8 组目视 ---')
    for rid,keep,rest,fa,fl in plan[:8]:
        k=[x for x in g.items() if x[0][0]==rid and x[1][0]['id']==keep['id']][0]
        print(' rid',rid,'keep',keep['id'],'s%s'%keep['seq'],'| 文本:',k[0][1][:90])
        for x in rest: print('     out',x['id'],'s%s'%x['seq'],'补答',fa,'补析',fl)
