import sys, os, json, time, importlib
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import app            # 完成 redeem.setup 与蓝图注册
import redeem
t=time.time()
r=redeem._build('八年级','上册','数学','全部',1,1,'北师大版','中')
print('返回类型', type(r).__name__, ' 耗时 %.1fs' % (time.time()-t))
if isinstance(r, tuple):
    print('tuple ->', str(r)[:200])
else:
    papers=r
    print('卷数', len(papers))
    allids=[]
    for p in papers:
        allids += p.get('ids', p.get('question_ids', []))
    print('题数合计', len(allids))
    print('含 990836:', 990836 in allids, ' 含 990863:', 990863 in allids)
    # 逐题检查选项净长
    import redeem as R
    qs = R._fetch(allids)
    bad=[]
    for q in qs:
        if q.get('kind')=='choice':
            try: ol=json.loads(q.get('options') or '[]')
            except: continue
            mx=max(R._net(x) for x in ol) if ol else 0
            if mx>80: bad.append((q['id'],mx))
    print('出卷里仍有超长选项的题:', len(bad), bad[:5])
