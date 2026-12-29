# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import img_guard as g, db
MD=r'E:\jin\netclass\data\media'
print('=== 重测 ===')
for t,rid in [(u'【IMG:p18840_p17_1.png，求航母','18840'),(u'【IMG:p59276_245.设函数','59276'),(u'【IMG:p58350_329.~因此','58350')]:
    out,k=g.close_heads(t, os.path.join(MD,rid))
    print(k,'|',out[:50])
print('无目录:',g.close_heads(u'【IMG:p1_2.png，后续',None))
print('完整:',g.close_heads(u'【IMG:p1_2.png】',None))
print()
print('=== 存量 dry ===')
OK=re.compile(u'【IMG:([^】\\n]{1,160})】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tot_ok=0; tot_bad=0; fixed=0; left=0; qs_fix=set(); qs_left=set()
    for qid,rid,st,op,an,anl in c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis from questions q where q.pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or u'【IMG:' not in f: continue
            bad=f.count(u'【IMG:')-len(OK.findall(f))
            if bad<=0: continue
            tot_bad+=bad
            nv,k=g.close_heads(f, os.path.join(MD,str(rid)))
            nbad=nv.count(u'【IMG:')-len(OK.findall(nv))
            fixed+=k; left+=nbad
            if k: qs_fix.add(qid)
            if nbad: qs_left.add(qid)
    print('断头总数',tot_bad,'| 可补',fixed,'处',len(qs_fix),'题 | 补不掉',left,'处',len(qs_left),'题')
