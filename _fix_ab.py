# -*- coding: utf-8 -*-
import sys, re, csv, json
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
CYC=[
 (r'0\.\s*4\^\(•\)\s*5\^\(•\)','0.4545…'),
 (r'﹣0\.\s*2\^\(⋅\)³\^\(⋅\)','﹣0.2323…'),
 (r'[-−]0\.\s*2\^\(⋅\)³\^\(⋅\)','﹣0.2323…'),
 (r'0\.\s*2\^\(⋅\)³\^\(⋅\)','0.2323…'),
 (r'﹣0\.6\s*6(?:\^\(⋅\)|⋅)','﹣0.666…'),
 (r'[-−]0\.6\s*6(?:\^\(⋅\)|⋅)','﹣0.666…'),
 (r'0\.1\s*5(?:\^\(⋅\)|⋅)','0.1555…'),
 (r'3\.33\^\(•\)','3.333…'),
 (r'﹣0\.\s*3\^\(⋅\)','﹣0.333…'),
 (r'[-−]0\.\s*3\^\(⋅\)','﹣0.333…'),
 (r'0\.\s*3\^\(•\)','0.333…'),
]
SIN_B1=re.compile(r'(sin|cos|tan)2(30|45|60|90)°')
SIN_B2=re.compile(r'sin2(\d{1,2})°')
SIN_B2DET=re.compile(r'sin2\d{1,2}°\s*[＋+]\s*sin2')
SIN_B3=re.compile(r'(sin|cos)2([αA])')
SIN_B3DET=re.compile(r'sin2[αA]\s*[＋+]\s*(?:cos2[αA]|sin2（)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for t in ('_cyc_bak','_sin2_bak'):
        ex=c.execute("select count(*) from sqlite_master where type='table' and name=?",[t]).fetchone()[0]
        if not ex: c.execute('create table %s as select * from questions where 0'%t)
    rows=c.execute("select id,stem,answer,analysis from questions where pickable=1").fetchall()
    cyc=[]; sin=[]
    for qid,st,an,al in rows:
        if re.search(r'\^\([⋅·•]\)',(st or '')+(an or '')+(al or '')) or re.search(r'0\.\s*[0-9] [0-9](?:\^\(⋅\)|⋅)',(st or '')+(an or '')+(al or '')):
            old=[st or '',an or '',al or '']
            new=[x for x in old]
            for i,x in enumerate(old):
                for p,rp in CYC: new[i]=re.sub(p,rp,new[i])
            if new!=old: cyc.append((qid,old,new))
        t=' '.join([st or '',an or '',al or ''])
        if not (SIN_B1.search(t) or SIN_B2DET.search(t) or SIN_B3DET.search(t)): continue
        old=[st or '',an or '',al or '']
        new=[x for x in old]
        for i,x in enumerate(old):
            y=SIN_B1.sub(lambda m: m.group(1)+'²'+m.group(2)+'°',x)
            if SIN_B2DET.search(t): y=SIN_B2.sub(lambda m: 'sin²'+m.group(1)+'°',y)
            if SIN_B3DET.search(t):
                y=SIN_B3.sub(lambda m: m.group(1)+'²'+m.group(2),y)
                y=y.replace('sin2（','sin²（')
            new[i]=y
        if new!=old: sin.append((qid,old,new))
    print('循环点族命中',len(cyc),'| sin²族命中',len(sin))
    led1=[]; led2=[]
    for qid,old,new in cyc:
        c.execute('insert into _cyc_bak select * from questions where id=?',[qid])
        for k,(a,b) in enumerate(zip(old,new)):
            if a!=b: led1.append([qid,['stem','answer','analysis'][k],clean(a)[:300],clean(b)[:300]])
        c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[new[0],new[1],new[2],qid])
    for qid,old,new in sin:
        c.execute('insert into _sin2_bak select * from questions where id=?',[qid])
        for k,(a,b) in enumerate(zip(old,new)):
            if a!=b: led2.append([qid,['stem','answer','analysis'][k],clean(a)[:300],clean(b)[:300]])
        c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[new[0],new[1],new[2],qid])
    c.commit()
    p1=r'E:\jin\netclass\data\export\循环小数记号_修复_20261214.csv'
    with open(p1,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','字段','前','后']); w.writerows(led1)
    p2=r'E:\jin\netclass\data\export\sin平方上标_修复_20261214.csv'
    with open(p2,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','字段','前','后']); w.writerows(led2)
    print('循环%条 %d 处 | sin² %d 题 %d 处'%(0,len(led1),len(sin),len(led2)))
    print('残留 ^(⋅) 池内', c.execute("select count(*) from questions where pickable=1 and (stem like '%^(⋅)%' or stem like '%^(·)%' or stem like '%^(•)%')").fetchone()[0])
    for qid in (1729850,1927763):
        r=c.execute('select stem,answer,analysis from questions where id=?',[qid]).fetchone()
        print('---',qid)
        print('STEM',(r[0] or '').replace('\n','\\n')[:260])
        print('ANS',(r[1] or '')[:80])
        print('ANL',(r[2] or '').replace('\n','\\n')[:320])
