# -*- coding: utf-8 -*-
import sys, json, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
BK=re.compile(u'【知识点\\s*\\d|【题型\\s*\\d|【变式\\s*\\d')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,resource_id,analysis,options from questions where pickable=1 and
                      (analysis like '%【知识点%' or analysis like '%【题型%' or analysis like '%【变式%'
                       or options like '%【知识点%' or options like '%【题型%' or options like '%【变式%')""").fetchall()
    print('残留',len(rows))
    for q,rid,an,op in rows[:8]:
        m=BK.search(an or '')
        print(q,'| A@',m.start() if m else None,'|',repr((an or '')[max(0,(m.start() if m else 0)-50):(m.start() if m else 60)]),'| O:',(op or '')[:80].replace('\n','⏎'))
    out=r'E:\jin\netclass\data\export\板块标题残留_待核_20261214.csv'
    with open(out,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['id','resource_id','解析命中前后100字','选项'])
        for q,rid,an,op in rows:
            m=BK.search(an or '')
            i=m.start() if m else 0
            w.writerow([q,rid,(an or '')[max(0,i-100):i+60].replace('\n','⏎'),(op or '')[:140].replace('\n','⏎')])
    print('台账',out)
