# -*- coding: utf-8 -*-
import sys, csv, re
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    pool=tuple(c.execute('select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and coalesce(r.internal_only,0)=0').fetchone())
    print('当前池（pickable=1 且非仅内部）',pool)
    rows=[]
    for qid,rid,st,anl,rname,grade,ed in c.execute('''select q.id,q.resource_id,q.stem,q.analysis,r.name,r.grade,r.edition
        from questions q join resources r on r.id=q.resource_id
        where r.subject='数学' and r.stage='初中' and coalesce(r.internal_only,0)=0
          and (q.stem like '%向量%' or q.analysis like '%向量%')''').fetchall():
        seg=''
        for f in (st,anl):
            if f and u'向量' in f:
                i=f.find(u'向量'); seg=f[max(0,i-25):i+25].replace('\n',' ')
                break
        rows.append([qid,rid,rname,grade,ed,seg])
    print('其他初中数学卷「向量」命中题',len(rows),'涉及卷',len(set(x[1] for x in rows)))
    with open(r'E:\jin\netclass\data\export\初中池内其他向量题_待核_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷id','卷名','年级','版本','向量上下文']); wr.writerows(rows)
    for x in rows[:6]: print(' ',x[0],'|',x[2][:40],'|',x[5][:60])
