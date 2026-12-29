# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(u): return ''.join(ch for ch in u if not (0xD800<=ord(ch)<=0xDFFF))
OLD1='若 x =5，则x＝___．\nx−y 3 y'
NEW1='若 (x)/(x−y) = (5)/(3) ，则 (x)/(y) ＝___．'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for t in ('_mathfix_bak','_mat_out_bak'):
        ex=c.execute("select count(*) from sqlite_master where type='table' and name=?",[t]).fetchone()[0]
        if not ex: c.execute('create table %s as select * from questions where 0'%t)
    # A 分式还原
    ids=[r[0] for r in c.execute("select id from questions where stem=?",[OLD1]).fetchall()]
    print('分式还原命中',ids)
    led=[]
    for qid in ids:
        c.execute('insert into _mathfix_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[NEW1,qid])
        led.append([qid,'stem',clean(OLD1),clean(NEW1)])
    # B 1893629 素材表
    st=c.execute('select stem from questions where id=1893629').fetchone()[0]
    a='时刻 12 点 13 点 14 点 15 点\n素材 2\n角𝛼的正切值 4 3 2.5 2'
    b='时刻 12 点 13 点 14 点 15 点\n角𝛼的正切值 4 3 2.5 2\n素材 2'
    a2='素材 3\n以保证龙舌兰有充足的光照，如图②'
    b2='以保证龙舌兰有充足的光照，\n素材 3\n如图②'
    ok1=a in st; ok2=a2 in st
    print('1893629 表格段命中',ok1,'素材3段命中',ok2)
    if ok1 or ok2:
        c.execute('insert into _mathfix_bak select * from questions where id=1893629')
        st2=st.replace(a,b).replace(a2,b2)
        c.execute('update questions set stem=? where id=1893629',[st2])
        led.append([1893629,'stem(素材表)','片段重排','见v'])
    # C 出池两条
    outids=[1888654,1892119]
    before=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    for qid in outids:
        c.execute('insert into _mat_out_bak select * from questions where id=?',[qid])
        c.execute('update questions set pickable=0 where id=?',[qid])
    c.commit()
    after=c.execute('select count(*) from questions where pickable=1').fetchone()[0]
    print('池',before,'->',after)
    p=r'E:\jin\netclass\data\export\题干修复_分式与素材表_20261214.csv'
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','字段','前','后']); w.writerows(led)
    # 统计 analysis 空
    print('池内 analysis 空',c.execute("select count(*) from questions where pickable=1 and (analysis is null or trim(analysis)='')").fetchone()[0])
    print('池内 has_answer=1 且 analysis 空',c.execute("select count(*) from questions where pickable=1 and has_answer=1 and (analysis is null or trim(analysis)='')").fetchone()[0])
    print('--- 1893629 修后 ---')
    st3=c.execute('select stem from questions where id=1893629').fetchone()[0]
    i=st3.find('时刻')
    print(st3[max(0,i-60):i+220].replace('\n','\\n'))
    print('--- 1258452 修后 ---')
    print(c.execute('select stem,answer from questions where id=1258452').fetchone())
