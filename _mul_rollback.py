# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
n=0
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,options,answer,analysis from _mul_bak").fetchall()
    for qid,st,op,an,al in rows:
        def fix(x):
            return x.replace('´','×') if x else x
        c.execute("update questions set stem=?,options=?,answer=?,analysis=? where id=?",
                  [fix(st),fix(op),fix(an),fix(al),qid])
        n+=1
    c.commit()
    print('回滚题数',n)
    # 复核：×10 后上标残留
    bad=c.execute("select count(*) from questions where pickable=1 and options like '%×10⁰%'").fetchone()[0]
    print('误改 ×10⁰ 残留',bad)
    for qid in (32751,33207,202175,178278):
        r=c.execute("select stem,options,answer,analysis from questions where id=?",[qid]).fetchone()
        t=' | '.join(x for x in r if x)
        print(qid,'|',t[:110].replace('\n','⏎'))
