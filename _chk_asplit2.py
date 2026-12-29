# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n1=c.execute("select count(*) from questions where pickable=1 and answer like '%【答案】%' and length(coalesce(analysis,''))>=20").fetchone()[0]
    n2=c.execute("select count(*) from questions where pickable=1 and answer like '%【答案】%'").fetchone()[0]
    pool=c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.internal_only=0").fetchone()[0]
    bak=c.execute("select count(*) from _asplit2_bak").fetchone()[0]
    print('answer 含【答案】且 analysis≥20 :',n1)
    print('answer 含【答案】 总:',n2)
    print('池量:',pool,'| _asplit2_bak:',bak)
    # 抽 3 条验证
    for r in c.execute("select id,answer from questions where id in (1080239,1120916,1169255)"):
        print('#%d -> %s'%(r[0],(r[1] or '')[:60].replace(chr(10),'~')))
