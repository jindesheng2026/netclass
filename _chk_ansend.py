# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
import csv
csv.field_size_limit(1<<30)
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\解析末尾残缺_20261214.csv',encoding='utf-8-sig')))
ids=[int(r[0]) for r in rows[1:]]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    has=0; emp=0; short=0; samples=[]
    for qid in ids:
        a=c.execute("select coalesce(answer,'') from questions where id=?",[qid]).fetchone()[0].strip()
        if not a: emp+=1
        elif len(a)<=20: short+=1; samples.append((qid,a[:20]))
        else: has+=1
    print('答案空',emp,'| 答案短(≤20)',short,'| 答案长',has)
    print()
    for x in samples[:10]: print('#%d 答案:%s'%(x[0],x[1].replace(chr(10),'~')))
