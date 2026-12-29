# -*- coding: utf-8 -*-
import sys, csv, datetime, re
sys.path.insert(0,r'E:\jin\netclass')
import db
def clean(s): return re.sub(u'[\ud800-\udfff]','',s or '')
qid=1561959
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    before=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    r=c.execute("select id,resource_id,seq,stem,pickable from questions where id=?",[qid]).fetchone()
    print('查',tuple(r)[:3] if r else None,'pickable',r[4] if r else None)
    nm=c.execute("select name from resources where id=?",[r[1]]).fetchone()
    c.execute("insert into _anlblk_bak select * from questions where id=?",[qid])
    c.execute("update questions set pickable=0 where id=?",[qid])
    c.execute("insert into quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) values(?,?,?,?,?,?,?,1)",
              [qid,r[1],'anl_swallow',1,'§107 截断保留题，按整题拦截口径下线',datetime.datetime.now().isoformat(' '),'gate_q19_blk'])
    after=c.execute("select count(*) from questions where pickable=1").fetchone()[0]
    print('池量 %d -> %d'%(before,after))
p=r'E:\jin\netclass\data\export\解析吞下一题_下线_20261214.csv'
with open(p,'a',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow([qid,r[1],r[2],clean(nm[0] if nm else ''),clean((r[3] or '')[:160])])
print('台账追加 1 行')
