# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
P=re.compile(r'\(\s*(-?\d+)\s*\)\s*/\s*\(\s*(-?\d+)\s*\)')
def f(m): return m.group(1)+'/'+m.group(2)
def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    if not c.execute("select count(*) from sqlite_master where type='table' and name='_fp_bak'").fetchone()[0]:
        c.execute('create table _fp_bak as select * from questions where 0')
    rows=c.execute("select id,stem,answer,analysis from questions where pickable=1").fetchall()
    led=[]; nq=0; nph=0
    for qid,st,an,al in rows:
        a,b,c3=st or '',an or '',al or ''
        if not P.search(a+b+c3): continue
        na,nb,nc=P.sub(f,a),P.sub(f,b),P.sub(f,c3)
        if (na,nb,nc)==(a,b,c3): continue
        cnt=len(P.findall(a+b+c3))
        c.execute('insert into _fp_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[na,nb,nc,qid])
        nq+=1; nph+=cnt
        led.append((qid,cnt,clean(a)[:60],clean(na)[:60]))
    c.commit()
    print('修题',nq,'处数',nph)
    c.execute("update questions set stem=? where id=1726313",[u'（2023秋·江苏泰州·七年级校考期末）已知 4m+2n﹣5=m+5n，利用等式的性质比较 m 与 n 的大小关系：m______n（填“＞”，“＜”或“=”）．'])
    c.execute("update questions set pickable=0 where id=2094747")
    c.commit()
    print('1726313:',c.execute('select stem,answer,analysis from questions where id=1726313').fetchone()[0])
    print('1726313 anl:',(c.execute('select analysis from questions where id=1726313').fetchone()[0] or '')[:80])
    print('池量',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    with open(r'E:\jin\netclass\data\export\拍平分式还原_20261214.csv','w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp); w.writerow(['题号','处数','替换前(截)','替换后(截)'])
        for x in led: w.writerow(x)
    print('台账',len(led))
