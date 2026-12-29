# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('库内已有 sin² 题数', c.execute("select count(*) from questions where stem like '%sin²%'").fetchone()[0])
    rows=c.execute("select id,stem,answer,analysis from questions where pickable=1 and (stem like '%sin2%' or stem like '%cos2%' or stem like '%tan2%')").fetchall()
    b1=set(); b2=set(); b3=set(); ret=set()
    for qid,st,an,al in rows:
        t=' '.join([st or '',an or '',al or ''])
        if re.search(r'(sin|cos|tan)2(30|45|60|90)°',t): b1.add(qid)
        if re.search(r'sin2\d{1,2}°\s*[＋+]\s*sin2',t): b2.add(qid)
        if re.search(r'sin2[αA][＋+]\s*cos2[αA]',t) or re.search(r'sin2α\s*[＋+]\s*sin2（',t): b3.add(qid)
        if re.search(r'tan2[αA]\s*=' ,t) or re.search(r'（cos2[αA]，sin2[αA]）',t): ret.add(qid)
    print('B1 角度型',len(b1),'B2 序列型',len(b2),'B3 希腊安全型',len(b3),'反例(倍角)',len(ret))
    print('并集',len(b1|b2|b3))
    print('--- B2 明细 ---')
    for qid in list(b2)[:6]:
        r=c.execute('select substr(stem,1,260) from questions where id=?',[qid]).fetchone()
        print(' ',qid,(r[0] or '').replace('\n','\\n')[:250])
    print('--- B3 明细 ---')
    for qid in list(b3)[:8]:
        r=c.execute('select substr(stem,1,200) from questions where id=?',[qid]).fetchone()
        print(' ',qid,(r[0] or '').replace('\n','\\n')[:190])
