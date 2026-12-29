# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for x in c.execute('select internal_only,count(*) from resources group by internal_only'): print('io',tuple(x))
    print('--- 736643 含向量题抽样 ---')
    for qid,st in c.execute("select id,stem from questions where resource_id=736643 and (stem like '%向量%' or analysis like '%向量%') limit 5").fetchall():
        print(qid,'|',(st or '')[:100])
    print('--- 736636 全册题干抽样 ---')
    for qid,st in c.execute("select id,stem from questions where resource_id=736636 order by seq limit 6").fetchall():
        print(qid,'|',(st or '')[:90])
