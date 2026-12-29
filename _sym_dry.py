# -*- coding: utf-8 -*-
import sys, re, csv, os
sys.path.insert(0,r'E:\jin\netclass')
import db
BAD=re.compile(u'[\\u9220-\\u92FF][\\u4e00-\\u9fff]')
def clean(s):
    return ''.join(ch for ch in s if not (0xD800 <= ord(ch) <= 0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,q.answer,q.analysis,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and (q.stem like '%鈭%' or q.stem like '%鈻%' or q.analysis like '%鈭%' or q.analysis like '%鈻%' or q.answer like '%鈭%' or q.answer like '%鈻%')").fetchall()
    out=[]
    for qid,rid,seq,st,an,al,name in rows:
        ms=BAD.findall((st or '')+'|'+(an or '')+'|'+(al or ''))
        if ms: out.append((qid,rid,seq,len(ms),'sym',name))
    # 734387 卷内 掳/伪
    rows2=c.execute("select q.id,q.resource_id,q.seq,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.resource_id=734387 and (stem like '%掳%' or analysis like '%掳%' or answer like '%掳%' or stem like '%伪%' or analysis like '%伪%' or answer like '%伪%')").fetchall()
    have={x[0] for x in out}
    for qid,rid,seq,name in rows2:
        if qid not in have: out.append((qid,rid,seq,0,'deg_alpha',name))
    print('待出池',len(out))
    from collections import Counter
    print(Counter(x[1] for x in out))
    p=os.path.join(r'E:\jin\netclass\data\export','符号字体损坏_出池清单_20261213.csv')
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','乱码处数','类型','卷名'])
        for x in sorted(out,key=lambda y:(y[1],y[2])):
            w.writerow([x[0],x[1],x[2],x[3],x[4],clean(x[5])])
    print('台账',p)
