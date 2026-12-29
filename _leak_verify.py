# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
IMG=re.compile(r'【IMG:[^】]*】')
def norm(s):
    s=IMG.sub('',s or '')
    return re.sub(u'[\\s\\u3000]','',s)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute('select id,seq,stem,answer from questions where id=1769078').fetchone()
    print('1769078 改后:'); print(r[2]); print('答案:',repr(r[3]))
    print('--- 残留扫描（题干仍完整含答案值）---')
    rows=c.execute("select q.id,q.resource_id,q.stem,q.answer from questions q where q.pickable=1 and q.has_answer=1 and length(trim(q.answer))>=3 and length(trim(q.answer))<=40 and q.qtype<>'choice'").fetchall()
    res=0; ex=[]
    for qid,rid,st,an in rows:
        na=norm(an).rstrip('.')
        if len(na)<3: continue
        if norm(st).find(na)>=0:
            # 排除"答案出现在题干条件里"的？先全计
            res+=1
            if len(ex)<6: ex.append((qid,norm(st)[max(0,norm(st).find(na)-25):norm(st).find(na)+len(na)+5]))
    print('仍含答案值的题',res)
    for e in ex: print('  ',e[0],e[1])
