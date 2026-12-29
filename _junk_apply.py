# -*- coding: utf-8 -*-
import sys, re, csv, time, datetime
sys.path.insert(0, r'E:\jin\netclass')
import db
p=r'E:\jin\netclass\data\export\题干页脚行清理_dry_20261213.csv'
rows=[(int(r['qid']),int(r['rid']),r['旧题干'],r['新题干']) for r in csv.DictReader(open(p,encoding='utf-8-sig'))]
print('待更新',len(rows))
ts=datetime.datetime.now().strftime('%Y%m%d%H%M%S')
t0=time.time()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    c.execute('CREATE TABLE IF NOT EXISTS _stem_junk_bak(qid INTEGER, rid INTEGER, stem TEXT, ts TEXT)')
    c.execute('DELETE FROM _stem_junk_bak')
    for qid,rid,o,n in rows:
        c.execute('insert into _stem_junk_bak(qid,rid,stem,ts) values(?,?,?,?)',(qid,rid,o,ts))
    c.commit()
    n=0
    for qid,rid,o,nw in rows:
        cur=c.execute('update questions set stem=? where id=? and stem=?',(nw,qid,o))
        n+=cur.rowcount
        if n % 2000 == 0: c.commit()
    c.commit()
    print('备份',c.execute('select count(*) from _stem_junk_bak').fetchone()[0],'实际更新',n,'%.0fs'%(time.time()-t0))
    bad=0
    for qid,rid,o,nw in rows[:5000]:
        s=c.execute('select stem from questions where id=?',(qid,)).fetchone()[0]
        if s.strip()!=nw.strip(): bad+=1
    print('抽查5000条不一致',bad)
    print('pickable',c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('总题',c.execute('select count(*) from questions').fetchone()[0])
