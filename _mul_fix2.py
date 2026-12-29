# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SUP={'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹'}
RS=re.compile(r'(×10)([0-9])(?![0-9])')
nM=0; nSup=0; nq=0
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _mul_bak as select * from questions where 0")
    c.execute("delete from _mul_bak")
    cnt_div=c.execute("select count(*) from questions where pickable=1 and (stem like '%¸%' or options like '%¸%' or answer like '%¸%' or analysis like '%¸%')").fetchone()[0]
    print('¸(÷) 题数',cnt_div)
    cur=c.execute("""select q.id,q.stem,q.options,q.answer,q.analysis from questions q join resources rs on rs.id=q.resource_id
                     where q.pickable=1 and rs.subject like '%数学%'""")
    while True:
        rows=cur.fetchmany(500)
        if not rows: break
        for qid,st,op,an,al in rows:
            o=(st,op,an,al)
            t=' '.join(x for x in o if x)
            if not t: continue
            if ('´' not in t) and (RS.search(t) is None): continue
            nn=[]; hit=False; sCnt=0
            for x in o:
                if not x: nn.append(x); continue
                y=x
                if '´' in y:
                    nM+=y.count('´'); y=y.replace('´','×'); hit=True
                m=RS.findall(y)
                if m:
                    sCnt+=len(m); y=RS.sub(lambda mm: mm.group(1)+SUP[mm.group(2)], y); hit=True
                nn.append(y)
            if hit:
                nSup+=sCnt; nq+=1
                c.execute("insert into _mul_bak select * from questions where id=?",[qid])
                c.execute("update questions set stem=?,options=?,answer=?,analysis=? where id=?",nn+[qid])
    c.commit()
    print('改题数',nq,'| ´→× 处数',nM,'| ×10→上标 处数',nSup)
    print('备份',c.execute("select count(*) from _mul_bak").fetchone()[0])
    for qid in (1908646,1843559,1876818):
        r=c.execute("select stem,options,answer from questions where id=?",[qid]).fetchone()
        print(qid,'|',r[0][:60].replace('\n','⏎'),'| OPT:',r[1],'| ANS:',r[2])
    left=c.execute("select count(*) from questions where pickable=1 and (stem like '%´%' or options like '%´%')").fetchone()[0]
    print('残留 ´ 题数',left)
