# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
IDS=[736634,736635,736636,736637,736644,736689]
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _vec_bak as select * from resources where 0')
    rows=[]
    for i in IDS:
        t=tuple(c.execute('select id,name,grade,subject,stage,edition,chapter,unit,question_count,internal_only from resources where id=?',[i]).fetchone())
        rows.append(t)
    print('待改 %d 卷'%len(rows))
    for t in rows: print(' ',t)
    for i in IDS:
        c.execute('insert into _vec_bak select * from resources where id=?',[i])
        c.execute('update resources set internal_only=1 where id=?',[i])
    c.commit()
    tot=tuple(c.execute('select count(*),sum(pickable) from questions where resource_id in (%s)'%','.join(map(str,IDS))).fetchone())
    print('6卷题数/可抽',tot)
    print('全库 io=1 卷数',tuple(c.execute('select count(*) from resources where internal_only=1').fetchone()))
    with open(r'E:\jin\netclass\data\export\沪教54向量族_仅内部_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['卷id','卷名','年级','学科','学段','版本','章','题数','改前internal_only'])
        wr.writerows(rows)
    print('台账已写')
