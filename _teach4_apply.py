# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
B=re.compile(u'\\[\\s*解析\\s*\\]|\\[\\s*答案\\s*\\]|\\[\\s*分\\s*析\\s*\\]|【\\s*(?:技巧方法|方法归纳|方法总结|解题思路|思路点拨|知识要点|知识点梳理|规律总结|点睛|基础知识|奇函数|偶函数|幂函数)\\s*】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _teach4_bak as select * from questions where 0')
    c.execute('delete from _teach4_bak')
    led=[]; shown=0
    for qid,st,rid,rname,src in c.execute("select q.id,q.stem,q.resource_id,r.name,q.src_seq from questions q join resources r on r.id=q.resource_id where q.pickable=1"):
        if not st: continue
        m=B.search(st)
        if not m: continue
        c.execute('insert into _teach4_bak select * from questions where id=?',[qid])
        c.execute('update questions set pickable=0 where id=?',[qid])
        led.append([qid,rid,rname or '',src,m.group(0),m.start(),len(st)])
        if shown<4:
            print('#%d %s | %s'%(qid,(rname or '')[:36],st[:90].replace(chr(10),'~'))); shown+=1
    c.commit()
    print('出池',len(led),'题 | 卷',len(set(x[1] for x in led)))
    with open(r'E:\jin\netclass\data\export\讲义讲解段伪题_出池_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷ID','卷名','题序','命中标记','标记位置','题干长度']); wr.writerows(led)
    print('台账已写')
    # 复核
    n=0
    for qid,st in c.execute("select q.id,q.stem from questions q where q.pickable=1"):
        if st and B.search(st): n+=1
    print('池内残留',n,'题')
