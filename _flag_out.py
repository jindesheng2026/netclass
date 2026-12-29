# -*- coding: utf-8 -*-
import sys, csv, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
TARGETS=['fig_orphan','stem_long','formula_lost_hint','missing_script','analysis_mixed','formula_lost','stem_tail_open','shared_fig']
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    qmap=collections.defaultdict(list)
    for f in TARGETS:
        for r in c.execute("select qf.qid from quality_flags qf join questions q on q.id=qf.qid where qf.flag=? and qf.active=1 and q.pickable=1",[f]).fetchall():
            qmap[r[0]].append(f)
    ids=sorted(qmap)
    print('待出池',len(ids))
    c.execute('drop table if exists _flag_out_bak')
    c.execute('create table _flag_out_bak as select * from questions where 0')
    for i in range(0,len(ids),400):
        ch=ids[i:i+400]
        c.execute('insert into _flag_out_bak select * from questions where id in (%s)'%','.join(str(x) for x in ch))
    print('备份',c.execute('select count(*) from _flag_out_bak').fetchone()[0])
    for i in range(0,len(ids),400):
        ch=ids[i:i+400]
        c.execute("update questions set pickable=0,txt_bad='质检标记批量出池',txt_reason='按质量标记全部出池(2026-12-13)' where id in (%s) and pickable=1"%','.join(str(x) for x in ch))
    c.commit()
    print('出池后 池内',c.execute('select sum(pickable) from questions').fetchone()[0])
    def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
    rows=c.execute('select q.id,q.resource_id,q.seq,q.stem,r.subject from questions q join resources r on r.id=q.resource_id where q.id in (%s)'%','.join(str(x) for x in ids)).fetchall()
    p=r'data\export\按质检标记出池_20261213.csv'
    with open(p,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['qid','resource_id','seq','flags','subject','题干'])
        for qid,rid,seq,st,subj in rows:
            w.writerow([qid,rid,seq,'|'.join(qmap[qid]),subj,clean((st or '').replace('\n',' ')[:80])])
    print('台账',p,len(rows))
    print('按flag计数',{k:len([1 for v in qmap.values() if k in v]) for k in TARGETS})
