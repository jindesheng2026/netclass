# -*- coding: utf-8 -*-
import sys, re, csv, datetime
sys.path.insert(0,r'E:\jin\netclass')
import qa, db
csv.field_size_limit(1<<30)
def clean(s):
    return re.sub(u'[\ud800-\udfff]','',s or '')
rows_out=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    before=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    c.execute("create table if not exists _leak3_bak as select * from questions where 0")
    allq=c.execute("select id,resource_id,seq,qtype,stem from questions where pickable=1").fetchall()
    names={}
    hit=[]
    for qid,rid,seq,qt,st in allq:
        qq={'id':qid,'resource_id':rid,'seq':seq,'qtype':qt,'stem':st or '','options':'[]','answer':'','analysis':'','_grade':''}
        r=qa.c_ans_leak(qq,{})
        if not r: continue
        if rid not in names:
            nm=c.execute("select name from resources where id=?",[rid]).fetchone()
            names[rid]=nm[0] if nm else ''
        hit.append((qid,rid,seq,qt,r,st or '',names[rid]))
    print('待出池',len(hit),'题 /',len(set(x[1] for x in hit)),'卷')
    for x in hit:
        c.execute("insert into _leak3_bak select * from questions where id=?",[x[0]])
        c.execute("update questions set pickable=0 where id=?",[x[0]])
        c.execute("insert into quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) values(?,?,?,?,?,?,?,1)",
                  [x[0],x[1],'ans_leak',1,x[4][:120],datetime.datetime.now().isoformat(' '),'gate_q20'])
    after=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    bak=c.execute("select count(*) from _leak3_bak").fetchone()[0]
    print('池量 %d -> %d（-%d）| 备份 _leak3_bak %d 条'%(before,after,before-after,bak))
    rows_out=[[x[0],x[1],x[2],x[3],x[4],clean(x[6]),clean(x[5][:200])] for x in hit]
p=r'E:\jin\netclass\data\export\题干泄答案_出池_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','qtype','命中形态','卷名','题干片段'])
    w.writerows(rows_out)
print('台账',p,len(rows_out),'条')
