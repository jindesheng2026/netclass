# -*- coding: utf-8 -*-
import sys, re, collections, json
sys.path.insert(0,r'E:\jin\netclass')
import db
def norm(s):
    s=re.sub(r'【IMG:[^】]*】','',s or '')
    return re.sub(r'\s+','',s)
def stem_leak(stem,ans):
    if not ans: return False
    a=norm(ans)
    if len(a)<2: return False
    s=norm(stem)
    i=s.rfind(a)
    if i<0: return False
    head=s[max(0,i-8):i]
    return bool(re.search(r'(为|是|等于|=|：|:)$',head))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select resource_id,seq,stem,answer,analysis,qtype,options,id from questions where pickable=1").fetchall()
    g=collections.defaultdict(list)
    for rid,seq,st,an,al,qt,op,qid in rows:
        n=norm(st)
        if len(n)<8: continue
        g[(rid,n[:80])].append(dict(id=qid,seq=seq,stem=st or '',ans=an or '',al=al or '',qt=qt,leak=stem_leak(st or '',an or ''),alen=len(norm(st))))
    dups={k:v for k,v in g.items() if len(v)>1}
    stat=collections.Counter(); plan=[]
    for k,v in dups.items():
        v.sort(key=lambda x:(x['leak'], 0 if x['al'] else 1, 0 if x['ans'] else 1, x['seq']))
        keep=v[0]; rest=v[1:]
        fill_a = (not keep['ans']) and any(r['ans'] for r in rest)
        fill_al = (not keep['al']) and any(r['al'] for r in rest)
        if keep['leak']:
            stat['保留者仍含答案(跳过)']+=1
            continue
        if fill_a or fill_al: stat['合并(补答案/解析)']+=1
        else: stat['仅出池重复']+=1
        plan.append((k[0],keep,rest,fill_a,fill_al))
    print('重复组',len(dups),'| 计划',len(plan))
    for k,v in stat.items(): print('  ',k,v)
    extra_out=sum(len(r[1]) for r in plan)
    print('出池条数',extra_out)
    print('--- 样本 ---')
    for rid,keep,rest,fa,fal in plan[:6]:
        print(' rid',rid,'保留',keep['id'],'s%s'%keep['seq'],'补答',fa,'补析',fal,'| 出池',[x['id'] for x in rest])
    # 735892 预览
    for rid,keep,rest,fa,fal in plan:
        if rid==735892:
            print('735892 保留 s%s'%keep['seq'],'补答',fa,'补析',fal,'出池',[(x['seq'],x['id']) for x in rest])
