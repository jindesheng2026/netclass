# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('drop table if exists _t2_bak')
    c.execute('create table _t2_bak as select id,analysis from questions where id=1903752')
    a=c.execute('select analysis from questions where id=1903752').fetchone()[0]
    a2=a.replace(u'－5t2＋20t',u'－5t²＋20t')
    c.execute('update questions set analysis=? where id=1903752',[a2]); c.commit()
    print('修后:',repr(c.execute('select analysis from questions where id=1903752').fetchone()[0]))
    print('='*60)
    pat=re.compile(u'[0-9]t2(＋|\\+|-|－|;|；|，)')
    for qid,rid,an in c.execute("select id,resource_id,analysis from questions where pickable=1 and analysis like '%t2%'").fetchall():
        if not an or not pat.search(an): continue
        ev=[]
        for m in re.finditer(u't2',an):
            s=max(0,m.start()-14); ev.append(an[s:m.end()+10].replace('\n',' '))
        print(qid,rid,'|',' // '.join(ev[:3]))
