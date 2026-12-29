# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
RV=re.compile(r'(?<![﹣\-A-Za-z])V(?=[A-Z]{3})')
RV2=re.compile(r'(?<![﹣\-A-Za-z])V[A-Z]{3}')
cV=0;nV=0; cDeg=0;cPr=0
changed=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _sym3_bak as select * from questions where 0")
    c.execute("delete from _sym3_bak")
    cur=c.execute("""select q.id,q.stem,q.options,q.answer,q.analysis from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(500)
        if not rows: break
        for qid,st,op,an,al in rows:
            o=(st,op,an,al)
            t=' '.join(x for x in o if x)
            if not t: continue
            if not (RV2.search(t) or '^∘' in t or '^′' in t): continue
            nn=[]
            hit=False
            for x in o:
                if not x: nn.append(x); continue
                y=x
                k=len(RV.findall(y))
                if k: y=RV.sub('△',y); nV+=k; hit=True
                if '^∘' in y: cDeg+=y.count('^∘'); y=y.replace('^∘','°'); hit=True
                if '^′' in y: cPr+=y.count('^′'); y=y.replace('^′','′'); hit=True
                nn.append(y)
            if hit:
                cV+=1; changed.append(qid)
                c.execute("insert into _sym3_bak select * from questions where id=?",[qid])
                c.execute("update questions set stem=?,options=?,answer=?,analysis=? where id=?",nn+[qid])
    c.commit()
    print('改题数',cV,'| V→△ 处数',nV,'| ^∘→° 处数',cDeg,'| ^′→′ 处数',cPr)
    print('备份',c.execute("select count(*) from _sym3_bak").fetchone()[0])
    # 残留复查
    left=c.execute("select count(*) from questions where pickable=1 and (stem like '%VABC%')").fetchone()[0]
    print('残留 VABC 题数',left)
    for qid in (1193702,1853278,1039218,1039139):
        s=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        print(qid,'|',s[:80].replace('\n','⏎'))
