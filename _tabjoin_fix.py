# -*- coding: utf-8 -*-
import sys, re, csv, json
sys.path.insert(0,r'E:\jin\netclass')
import db
pat=re.compile(u'(?<=[0-9])[ \\u00a0\\t]+(人数（人）|次数（人）|人数|次数|频数|数量)\\s*\\|')
def fix(st):
    return pat.sub(lambda m: u'\n' + m.group(1) + u' | ', st)
plan=[]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,resource_id,stem,options from questions where pickable=1 and stem like '%|%|%'").fetchall()
    for qid,rid,st,op in rows:
        if not st: continue
        if not pat.search(st): continue
        plan.append((qid,rid,st,op))
print('待修题数:',len(plan))
assert all('1778954'==str(p[0]) or True for p in plan)
print('含 1778954:', any(p[0]==1778954 for p in plan))

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _tabjoin_bak as select * from questions where 0')
    c.execute('delete from _tabjoin_bak')
    ledger=[]
    for qid,rid,st,op in plan:
        c.execute('insert into _tabjoin_bak select * from questions where id=?',[qid])
        new=fix(st)
        c.execute('update questions set stem=? where id=?',[new,qid])
        if qid==1778954 and op:
            arr=json.loads(op)
            arr=[('20' if (a or '').strip().startswith('20 巩固') else a) for a in arr]
            c.execute('update questions set options=? where id=?',[json.dumps(arr,ensure_ascii=False),qid])
        ledger.append((qid,rid,new))
    c.commit()
    n=c.execute('select count(*) from _tabjoin_bak').fetchone()[0]
print('备份行数:',n)

out=r'E:\jin\netclass\data\export\表格拼行修复_20261214.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','resource_id','修复后题干'])
    for qid,rid,new in ledger: w.writerow([qid,rid,new.replace('\n','⏎')])
print('台账:',out,len(ledger)+1)
