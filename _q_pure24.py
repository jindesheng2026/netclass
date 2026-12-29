# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for r in csv.DictReader(open(r'E:\jin\netclass\data\export\分式内容丢失_分类_20261214.csv',encoding='utf-8-sig')):
        if r['类型']!='纯数字': continue
        qid=int(r['题号'])
        st=tuple(c.execute('select stem from questions where id=?',[qid]).fetchone())[0]
        print('='*66); print('#',qid)
        print((st or '')[:220])
