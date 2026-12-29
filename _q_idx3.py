# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in (6885,28636,33207,1886752,2091863):
        r=c.execute("select id,resource_id,seq,stem,options,answer,qtype,sub from questions where id=?",[qid]).fetchone()
        print('---',qid,'rid',r[1],'s',r[2],r[7],r[6])
        print('  stem',(r[3] or '')[:200].replace('\n','\\n'))
        print('  opt',(r[4] or '')[:200])
        print('  ans',r[5])
    print('--- 全库 ×100 形态出现 ---')
    rows=c.execute("select id,stem||'|'||options from questions where pickable=1 and (stem like '%×100%' or options like '%×100%') limit 5").fetchall()
    for x in rows: print(' ',x[0],re.findall(r'.{0,12}×10\d{0,3}.{0,8}',x[1])[:3])
