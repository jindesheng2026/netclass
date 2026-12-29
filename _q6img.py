# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (2130766,2213010,2130345,1878737,2255742,2102733):
        r=c.execute("select images,stem,options from questions where id=?",[qid]).fetchone()
        print('#%d images:%s'%(qid, r[0]))
        print('   stem全文:', (r[1] or '').replace(chr(10),'~'))
        print('   options:', r[2])
    # 2102733 邻居题
    print()
    print('--- rid742506 seq 20-25 ---')
    for r in c.execute("select id,seq,qtype,substr(stem,1,60),substr(answer,1,40) from questions where resource_id=742506 and seq between 20 and 25 order by seq"):
        print(tuple(r))
