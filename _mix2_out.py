# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
NQ=re.compile(r'\n[ \t]*[0-9]{1,2}[．.、]')
OPT=re.compile(r'[A-D][．.、]')
def cl(s,n):
    s=(s or '').replace('\n','⏎')
    return ''.join(ch for ch in s if not (0xD800<=ord(ch)<=0xDFFF))[:n]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.stem,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1").fetchall()
    hit=[]
    for qid,rid,seq,st,nm in rows:
        st=st or ''
        if len(st)<60: continue
        tail=st[-180:]
        ms=list(NQ.finditer(tail))
        if not ms: continue
        after=tail[ms[-1].end():]
        if len(OPT.findall(after))>=2: hit.append((qid,rid,seq,st,nm))
    print('候选',len(hit))
    c.execute('drop table if exists _mix2_bak2')
    c.execute('create table _mix2_bak2 as select * from questions where id in (%s)'%','.join(str(x[0]) for x in hit))
    c.executemany("update questions set pickable=0,txt_bad=?,txt_reason=? where id=?",
                  [('题干尾部并入下一题',"题干最后 180 字内含数字题号行，其后跟着另一题的 A/B/C/D 选项", x[0]) for x in hit])
    c.commit()
    print('备份',c.execute('select count(*) from _mix2_bak2').fetchone()[0])
    print('池内',c.execute('select sum(pickable) from questions').fetchone()[0])
    p=r'E:\jin\netclass\data\export\题干尾部并入下一题_出池清单_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','题干尾部','卷名'])
        for qid,rid,seq,st,nm in hit:
            w.writerow([qid,rid,seq,cl(st[-180:],180),cl(nm,70)])
    print(p)
