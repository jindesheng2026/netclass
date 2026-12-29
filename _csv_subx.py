# -*- coding: utf-8 -*-
import sys, csv, json
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[r[0] for r in c.execute('select distinct id from _subx_bak').fetchall()]
    rows=[]
    for qid in ids:
        old=c.execute('select options from _subx_bak where rowid=(select min(rowid) from _subx_bak where id=?)',[qid]).fetchone()[0]
        new=c.execute('select options from questions where id=?',[qid]).fetchone()[0]
        if old!=new:
            o=json.loads(old); n=json.loads(new)
            for x,y in zip(o,n):
                if x!=y: rows.append([qid,x,y])
    with open(r'E:\jin\netclass\data\export\下标x1x2修复_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','改前','改后'])
        wr.writerows(rows)
    print('备份题数',len(ids),'有差异题数',len(set(r[0] for r in rows)),'明细行',len(rows))
