# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT=re.compile(u'(?<![0-9])([0-9a-zA-Z])t2(＋|\\+|-|－|;|；)')
MATH=re.compile(u'(二次函数|抛物线|函数关系|函数表达式|解析式为)')
PHYS=re.compile(u'(力|速度|加速度|mg|动能|冲量|功率|sinθ|cosθ|mass)')
def fx(s):
    if not s: return s
    return PAT.sub(lambda m: m.group(1)+u't²'+m.group(2), s)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem,answer,analysis from questions where pickable=1 and (stem like '%t2%' or analysis like '%t2%' or answer like '%t2%')").fetchall()
    targets=[]
    for qid,rid,st,an,al in rows:
        blob=(st or '')+(an or '')+(al or '')
        if not PAT.search(blob) or PHYS.search(blob) or not MATH.search(blob): continue
        targets.append((qid,rid,st,an,al))
    print('目标题',len(targets))
    c.execute('drop table if exists _t3_bak')
    c.execute('create table _t3_bak as select id,resource_id,stem,answer,analysis from questions where 0')
    c.execute('create temp table _t3q(qid integer primary key)')
    c.executemany('insert into temp._t3q values(?)',[(t[0],) for t in targets])
    c.execute('insert into _t3_bak select q.* from questions q join temp._t3q t on t.qid=q.id')
    cnt=0; logs=[]
    for qid,rid,st,an,al in targets:
        n_st,n_an,n_al=fx(st),fx(an),fx(al)
        if (n_st,n_an,n_al)!=(st,an,al):
            c.execute('update questions set stem=?,answer=?,analysis=? where id=?',[n_st,n_an,n_al,qid]); cnt+=1
            logs.append((qid,rid,(st or '')[:0]+'|'+(al or '')[:0]))
    c.commit()
    print('已改',cnt)
    print(c.execute('select analysis from questions where id=1903752').fetchone()[0])
    print(c.execute('select substr(analysis,1,150) from questions where id=1163289').fetchone()[0])
    # 台账
    out=r'E:\jin\netclass\data\export\t2上标修复_20261213.csv'
    with open(out,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['qid','rid','改前片段','改后片段'])
        for qid,rid,st,an,al in targets:
            src=(al or '') if PAT.search(al or '') else (st or '')
            b=PAT.search(src)
            if b:
                w.writerow([qid,rid,src[max(0,b.start()-18):b.end()+12].replace('\n',' '),
                            fx(src[max(0,b.start()-18):b.end()+12]).replace('\n',' ')])
            else:
                w.writerow([qid,rid,'(answer)',fx(an or '')[:80]])
    print(out)
