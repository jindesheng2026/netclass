import sys, os, json, time
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import app, redeem as R
for g,term,ed,diff in [('八年级','上册','北师大版','中'),('七年级','上册','北师大版','中'),('九年级','上册','北师大版','难'),('八年级','下册','人教版','中')]:
    t=time.time(); r=R._build(g,term,'数学','全部',1,1,ed,diff)
    papers = r[0] if isinstance(r,tuple) else r
    if not isinstance(papers,list): print(g,'异常',str(r)[:100]); continue
    n=h=0
    for p in papers:
        for q in (p.get('qs') or []):
            n+=1
            if q.get('h'): h+=1
    print('%s%s %s %s → %d份/%d题/%.1fs/公式空洞题 %d (%.0f%%)'
          % (g,term,ed,diff,len(papers),n,time.time()-t,h,100.0*h/max(n,1)))
