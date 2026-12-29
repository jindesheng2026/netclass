# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
P1=re.compile(r'sin2([A-D])')
D1=re.compile(r'sin2[A-D]\s*[＋+]\s*sin2[A-D]')
D2=re.compile(r'sin2[αA]\s*[＋+]\s*sin2[(（]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    led=[]
    hits=[]
    for qid,st,an,al in c.execute("select id,stem,answer,analysis from questions where pickable=1").fetchall():
        t=' '.join([st or '',an or '',al or ''])
        if not (D1.search(t) or D2.search(t)): continue
        old=[st or '',an or '',al or '']; new=list(old)
        for i,x in enumerate(old):
            y=x
            if D1.search(t): y=re.sub(r'sin2([A-D])', r'sin²\1', y)
            y=y.replace('sin2(', 'sin²(').replace('sin2（', 'sin²（')
            if D2.search(t): y=re.sub(r'sin2([αA])\s*[＋+]\s*sin2[(（]', lambda m: 'sin²'+m.group(1)+m.group(0)[len('sin2'+m.group(1)):], y)
            new[i]=y
        if new!=old:
            hits.append(qid)
            c.execute('insert into _sin2_bak select * from questions where id=?',[qid])
            for k,(a,b) in enumerate(zip(old,new)):
                if a!=b: led.append([qid,['stem','answer','analysis'][k],clean(a)[:200],clean(b)[:200]])
            c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[new[0],new[1],new[2],qid])
    c.commit()
    print('补修题',len(hits),hits[:20])
    print('处',len(led))
    for qid in hits[:4]:
        r=c.execute('select substr(stem,1,220) from questions where id=?',[qid]).fetchone()
        print('  ',qid,(r[0] or '').replace('\n','\\n')[:210])
    p2=r'E:\jin\netclass\data\export\sin平方上标_修复_20261214.csv'
    with open(p2,'a',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerows(led)
    print('台账已追加', len(led))
