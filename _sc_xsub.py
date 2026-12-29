# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
PAT1=re.compile(u'x[12][＝=]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    n1=c.execute("select count(*) from questions where pickable=1 and (options like '%x1＝%' or options like '%x1=%' or options like '%x2＝%' or options like '%x2=%')").fetchone()[0]
    print('选项含 x1=/x2= :',n1)
    n2=c.execute("select count(*) from questions where pickable=1 and options like '%x²＝%'").fetchone()[0]
    print('选项含 x²＝ :',n2)
    both=c.execute("select count(*) from questions where pickable=1 and (options like '%x1＝%' or options like '%x1=%' or options like '%x2＝%' or options like '%x2=%') and options like '%x²＝%'").fetchone()[0]
    print('两者同时出现 :',both)
    rows=c.execute("select id,options from questions where pickable=1 and (options like '%x1＝%' or options like '%x1=%' or options like '%x2＝%' or options like '%x2=%') and options like '%x²＝%' limit 12").fetchall()
    for r in rows: print(' -',r[0],r[1][:160])
    print('--- 仅 x²＝ 样例 ---')
    rows=c.execute("select id,options from questions where pickable=1 and options like '%x²＝%' limit 10").fetchall()
    for r in rows: print(' *',r[0],r[1][:150])
