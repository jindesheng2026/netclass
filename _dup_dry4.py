# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
LEAD=re.compile(r'(计算下面各题|直接写出得数|解方程|化简|计算：|求下列各|先化简|解答下列各题|填空|选择|判断题|用简便方法计算|口算|看谁算得又对又快|列式计算|求未知数|脱式计算)')
def norm(s):
    s=re.sub(r'【IMG:[^】]*】','',s or '')
    return re.sub(r'\s+','',s)
def leak(stem,ans):
    if not ans: return False
    a=norm(ans)
    if len(a)<2: return False
    s=norm(stem); i=s.rfind(a)
    if i<0: return False
    return bool(re.search(r'(为|是|等于|=|：|:)$',s[max(0,i-8):i]))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select resource_id,seq,stem,answer,analysis,id,qtype from questions where pickable=1").fetchall()
    g=collections.defaultdict(list); skip=0
    for rid,seq,st,an,al,qid,qt in rows:
        n=norm(st)
        if len(n)<25: skip+=1; continue
        if LEAD.fullmatch(n[:24]) or (len(n)<40 and LEAD.search(n)): skip+=1; continue
        g[(rid,n)].append(dict(id=qid,seq=seq,ans=an or '',al=al or '',leak=leak(st or '',an or '')))
    dups={k:v for k,v in g.items() if len(v)>1}
    st=collections.Counter(); plan=[]; vols=set()
    for k,v in dups.items():
        vols.add(k[0])
        keep=min([x for x in v if not x['leak']] or v,key=lambda x:x['seq'])
        rest=[x for x in v if x['id']!=keep['id']]
        fa=(not keep['ans']) and any(x['ans'] for x in rest)
        fl=(not keep['al']) and any(x['al'] for x in rest)
        has=any(x['ans'] or x['al'] for x in rest)
        st['补答案' if fa else ('补解析' if fl else ('仅去重' if has else '无内容可并'))]+=1
        plan.append((k[0],keep,rest,fa,fl))
    print('跳过短/引导语',skip)
    print('严格重复组',len(dups),'涉及卷',len(vols),'多余',sum(len(v)-1 for v in dups.values()))
    for k2,n2 in st.items(): print('  ',k2,n2)
    print('735892 组',len([p for p in plan if p[0]==735892]),'出池',sum(len(p[2]) for p in plan if p[0]==735892))
    print('重复最多的卷 top6:')
    cnt=collections.Counter()
    for rid,keep,rest,fa,fl in plan: cnt[rid]+=len(rest)
    for rid,n in cnt.most_common(6):
        nm=c.execute('select name,question_count from resources where id=?',[rid]).fetchone()
        print('  ',rid,'多余',n,'/',nm[1],(nm[0] or '')[:50])
