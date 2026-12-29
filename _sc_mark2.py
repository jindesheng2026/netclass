# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0,r'E:\jin\netclass')
import db
BK=re.compile(u'【知识点\\s*\\d|【题型\\s*\\d|【变式\\s*\\d')
ids_o=[1645026,1648171,1649492,1677444,1723160,1724612,1727317,1728829,1746492,1763638]
ids_a=[1063725,1071777,1115098,1246380,1246475,1246555,1341964,1400990,1464150,1500000]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('### 选项含板块标题')
    for q in ids_o:
        r=c.execute("select id,options from questions where id=?",[q]).fetchone()
        if not r: continue
        print(q,'|',json.loads(r[1]))
    print()
    print('### 解析含板块标题（前后各40字）')
    rows=c.execute("select id,analysis from questions where pickable=1").fetchall()
    n=0
    for q,an in rows:
        m=BK.search(an or '')
        if not m: continue
        print(q,'| …',(an[max(0,m.start()-60):m.start()+60]).replace('\n','⏎'),'| 之后剩余',len(an)-m.end())
        n+=1
        if n>=10: break
