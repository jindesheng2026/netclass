# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
R=re.compile(r'(×10)([0-9])(?![0-9])')
print('=== ×10 上标 改前改后 抽样 15 ===')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[r[0] for r in c.execute("select id from _mul_bak limit 15")]
    for qid in ids:
        o=c.execute("select options,stem,answer,analysis from _mul_bak where id=?",[qid]).fetchone()
        n=c.execute("select options,stem,answer,analysis from questions where id=?",[qid]).fetchone()
        for i,f in enumerate(['OPTIONS','STEM','ANSWER','ANALYSIS']):
            a,b=o[i],n[i]
            if a and b and a!=b:
                m=R.search(a) or re.search('´',a)
                if m:
                    print(qid,f,'前:',a[max(0,m.start()-14):m.start()+22].replace('\n','⏎'))
                    j=b.find('×10')
                    print('          后:',b[max(0,j-14):j+22].replace('\n','⏎'))
                    break
print()
print('=== ¸(÷) 上下文 15 例 ===')
out=[]
with db.db() as c2:
    c2.execute('PRAGMA busy_timeout=900000')
    cur=c2.execute("""select q.id,q.stem,q.options,q.answer,q.analysis from questions q join resources rs on rs.id=q.resource_id
                      where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(2000)
        if not rows: break
        for qid,st,op,an,al in rows:
            t=' '.join(x for x in (st,op,an,al) if x)
            if '¸' in t:
                i=t.index('¸'); out.append((qid,t[max(0,i-18):i+22].replace('\n','⏎')))
                if len(out)>=15: break
        if len(out)>=15: break
for q,x in out: print(q,'|',x)
