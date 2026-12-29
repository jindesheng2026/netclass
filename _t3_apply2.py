# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'(?<![0-9])([0-9a-zA-Z])t2(＋|\\+|-|－|;|；)')
MATH=re.compile(u'(二次函数|抛物线|函数关系|函数表达式|解析式为)')
PHYS=re.compile(u'(力|速度|加速度|mg|动能|冲量|功率|sinθ|cosθ|mass)')
def fx(s):
    return PAT.sub(lambda m: m.group(1)+u't²'+m.group(2), s) if s else s
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem,answer,analysis from questions where pickable=1 and (stem like '%t2%' or analysis like '%t2%' or answer like '%t2%')").fetchall()
    targets=[t for t in rows if PAT.search((t[2] or '')+(t[3] or '')+(t[4] or '')) and not PHYS.search((t[2] or '')+(t[3] or '')+(t[4] or '')) and MATH.search((t[2] or '')+(t[3] or '')+(t[4] or ''))]
    print('目标题',len(targets))
    c.execute('drop table if exists _t3_bak')
    c.execute('create table _t3_bak as select * from questions where 0')
    c.execute('create temp table _t3q(qid integer primary key)')
    c.executemany('insert into temp._t3q values(?)',[(t[0],) for t in targets])
    c.execute('insert into _t3_bak select q.* from questions q join temp._t3q t on t.qid=q.id')
    cnt=0
    for qid,rid,st,an,al in targets:
        n=(fx(st),fx(an),fx(al))
        if n!=(st,an,al):
            c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[n[0],n[1],n[2],qid]); cnt+=1
    c.commit()
    print('已改',cnt,' 备份',c.execute('select count(*) from _t3_bak').fetchone()[0])
    print('1903752:',c.execute('select analysis from questions where id=1903752').fetchone()[0])
    print('1163289:',c.execute('select substr(analysis,60,120) from questions where id=1163289').fetchone()[0])
    out=r'E:\jin\netclass\data\export\t2上标修复_20261213.csv'
    with open(out,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','改前片段','改后片段'])
        for qid,rid,st,an,al in targets:
            src=al if PAT.search(al or '') else (st if PAT.search(st or '') else an)
            b=PAT.search(src or '')
            if b:
                seg=(src or '')[max(0,b.start()-18):b.end()+12].replace('\n',' ')
                w.writerow([qid,rid,seg,fx(seg).replace('\n',' ')])
    print('台账',out)
