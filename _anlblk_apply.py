# -*- coding: utf-8 -*-
import sys, csv, datetime, re
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
src=r'E:\jin\netclass\data\export\解析吞下一题_截断_20261214.csv'
qids=[]
with open(src,encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        try: qids.append(int(row['qid']))
        except: pass
print('台账 qid',len(qids),'去重',len(set(qids)))
qids=sorted(set(qids))
def clean(s): return re.sub(u'[\ud800-\udfff]','',s or '')
out=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute("create table if not exists _anlblk_bak as select * from questions where 0")
    before=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    still=[]
    for qid in qids:
        r=c.execute("select id,resource_id,seq,stem,pickable from questions where id=?",[qid]).fetchone()
        if not r: continue
        if r[4]!=1: continue
        still.append(r)
    print('台账中仍在池',len(still))
    names={}
    for qid,rid,seq,st,pk in still:
        if rid not in names:
            nm=c.execute("select name from resources where id=?",[rid]).fetchone()
            names[rid]=nm[0] if nm else ''
        c.execute("insert into _anlblk_bak select * from questions where id=?",[qid])
        c.execute("update questions set pickable=0 where id=?",[qid])
        c.execute("insert into quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) values(?,?,?,?,?,?,?,1)",
                  [qid,rid,'anl_swallow',1,'§107 截断保留题，按整题拦截口径下线',datetime.datetime.now().isoformat(' '),'gate_q19_blk'])
        out.append([qid,rid,seq,clean(names[rid]),clean((st or '')[:160])])
    after=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print('池量 %d -> %d（-%d）'%(before,after,before-after))
p=r'E:\jin\netclass\data\export\解析吞下一题_下线_20261214.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','rid','seq','卷名','题干前160字']); w.writerows(out)
print('台账',p,len(out))
