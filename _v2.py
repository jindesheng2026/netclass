# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('1258452:',tuple(c.execute('select stem,answer from questions where id=1258452').fetchone()))
    print('1184469:',tuple(c.execute('select stem,answer from questions where id=1184469').fetchone()))
    # sin2 误伤核查：备份里含倍角标志的题
    risk=[]
    for qid,st,al in c.execute('select id,stem,analysis from _sin2_bak').fetchall():
        t=(st or '')+' '+(al or '')
        if re.search(r'2\s*sin\s*[αA]\s*cos|sin2[αA]\s*=\s*2|tan2[αA]\s*=',t): risk.append(qid)
    print('sin2 备份中含倍角标志的题',len(risk),risk[:10])
    for qid in risk[:4]:
        nw=c.execute('select substr(stem,1,200) from questions where id=?',[qid]).fetchone()[0]
        print('   ',qid,(nw or '').replace('\n','\\n')[:190])
    # 抽查 sin² 结果 5 条
    for qid in (850171,1047956,1744907,1781579,2195798):
        r=c.execute('select substr(stem,1,180) from questions where id=?',[qid]).fetchone()
        print('   OK',qid,(r[0] or '').replace('\n','\\n')[:170])
