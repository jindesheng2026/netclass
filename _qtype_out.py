# -*- coding: utf-8 -*-
import sys, re, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
LET=re.compile(r'^[ABCD]$')
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.answer,q.stem,q.options,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.qtype in ('solve','fill')").fetchall()
    A=[];B=[];C=[]
    for qid,rid,seq,qt,an,st,op,name in rows:
        a=re.sub(u'[\\s\\u3000]','',an or '').strip('.。')
        if not LET.match(a): continue
        st=st or ''; op=(op or '').strip()
        if re.search(u'[ABCD]\\s*[.．、]', st): A.append((qid,rid,seq,qt,a,st,op,name))
        elif op not in ('','[]'): B.append((qid,rid,seq,qt,a,st,op,name))
        else: C.append((qid,rid,seq,qt,a,st,op,name))
    print('A %d B %d C %d 合计 %d'%(len(A),len(B),len(C),len(A)+len(B)+len(C)))
    p=r'E:\jin\netclass\data\export\qtype误标_出池清单_20261213.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','答案','类型','题干前80','卷名'])
        for typ,lst in (('A 题干内嵌选项',A),('B options已有选项',B),('C 无选项',C)):
            for x in sorted(lst,key=lambda y:(y[1],y[2])):
                w.writerow([x[0],x[1],x[2],x[3],x[4],typ,clean(re.sub(r'\s+',' ',x[5])[:80]),clean(x[7])])
    print('台账',p)
    ex=c.execute("select count(*) from sqlite_master where type='table' and name='_qtmis_out_bak'").fetchone()[0]
    if not ex: c.execute('create table _qtmis_out_bak as select * from questions where 0')
    before=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    n=0
    for lst in (A,B,C):
        for x in lst:
            c.execute('insert into _qtmis_out_bak select * from questions where id=?',[x[0]])
            c.execute('update questions set pickable=0 where id=?',[x[0]]); n+=1
    c.commit()
    after=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    print('出池 %d | 池 %d -> %d | 备份 %d'%(n,before,after,c.execute('select count(*) from _qtmis_out_bak').fetchone()[0]))
