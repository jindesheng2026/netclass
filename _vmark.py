# -*- coding: utf-8 -*-
import sys, json, re, csv, random
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
BK=re.compile(u'【知识点\\s*\\d|【题型\\s*\\d|【变式\\s*\\d')
BADEND=re.compile(u'[．。！？\\]）)]$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('### 抽样10条修复后解析尾部')
    rows=c.execute("select id,analysis from _bkmark_bak where id in (select id from questions where pickable=1)").fetchall()
    random.seed(7)
    for q,an in random.sample(rows,10):
        cur=c.execute("select analysis from questions where id=?",[q]).fetchone()[0]
        print(q,'| 原',len(an),'→ 现',len(cur),'| 尾:',repr((cur or '')[-40:]))
    # 残留
    left=c.execute("select count(*) from questions where pickable=1 and (analysis like '%【知识点%' or analysis like '%【题型%' or analysis like '%【变式%' or options like '%【知识点%' or options like '%【题型%' or options like '%【变式%')").fetchone()[0]
    print('残留',left)
    # 台账
    out=r'E:\jin\netclass\data\export\解析选项黏板块标题_修复_20261214.csv'
    b=c.execute("select id,resource_id,analysis,options from _bkmark_bak order by id").fetchall()
    with open(out,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['id','resource_id','修前解析尾部80字','修前选项'])
        for q,rid,an,op in b:
            w.writerow([q,rid,(an or '')[-80:].replace('\n','⏎'),(op or '')[:160].replace('\n','⏎')])
    print('台账',out,len(b))
    # 待核 720
    out2=r'E:\jin\netclass\data\export\解析黏板块标题_待核_20261214.csv'
    with open(out2,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['id','修前解析尾部80字'])
        for q,an,op in rows2 if False else []:
            pass
