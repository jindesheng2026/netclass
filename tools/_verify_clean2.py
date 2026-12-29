import sys, os, json, time
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app, redeem as R
for g,term,ed,diff in [('八年级','上册','北师大版','中'),('七年级','上册','北师大版','中'),('九年级','上册','北师大版','难')]:
    t=time.time(); r=R._build(g,term,'数学','全部',1,1,ed,diff)
    papers, warn = (r if isinstance(r,tuple) else (r,[]))
    if not isinstance(papers,list):
        print(g,'异常返回',str(r)[:120]); continue
    ids=[]
    for p in papers:
        qs=p.get('qs') or []
        ids += [q['id'] for q in qs]
    bad=[]
    for p in papers:
        for q in (p.get('qs') or []):
            if q.get('kind')=='choice':
                try: ol=json.loads(q.get('options') or '[]')
                except: continue
                mx=max(R._net(x) for x in ol) if ol else 0
                if mx>80: bad.append((q['id'],mx))
    print('%s%s %s 难度%s → %d 份 / %d 题 / %.1fs / 超长选项题 %d / 990836 %s'
          % (g,term,ed,diff,len(papers),len(ids),time.time()-t,len(bad),'在' if 990836 in ids else '不在'))
