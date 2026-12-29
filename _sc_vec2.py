# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[736635,736644,736637,736636,736689,736634]
    print('6卷合计',tuple(c.execute('select count(*),sum(pickable) from questions where resource_id in (%s)'%','.join(map(str,ids))).fetchone()))
    for i in ids:
        print(' ',i,tuple(c.execute('select count(*),sum(pickable) from questions where resource_id=?',[i]).fetchone()))
    # 其他初中卷 题干或解析含向量
    rows=c.execute('''select r.id,r.name,r.edition,r.grade,count(q.id)
      from resources r join questions q on q.resource_id=r.id
      where r.stage='初中' and r.id not in (%s)
        and (q.stem like '%%向量%%' or q.analysis like '%%向量%%')
      group by r.id order by 5 desc limit 20'''%','.join(map(str,ids))).fetchall()
    print('其他初中卷含「向量」字样的卷：',len(rows))
    for x in rows: print(' ',tuple(x))
