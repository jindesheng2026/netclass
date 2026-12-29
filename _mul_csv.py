# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
p1=r'E:\jin\netclass\data\export\1908646_修复_20261214.csv'
with open(p1,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','字段','改动'])
    w.writerow([1908646,'options','13´105/1.3´105/1.3´106/1.3´107 → 13×10⁵/1.3×10⁵/1.3×10⁶/1.3×10⁷'])
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[r[0] for r in c.execute("""select id from _mul_bak where
        stem like '%´%' or options like '%´%' or answer like '%´%' or analysis like '%´%'""")]
p2=r'E:\jin\netclass\data\export\乘号乱码´转×_20261214.csv'
with open(p2,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['qid','改动'])
    for q in ids: w.writerow([q,'´ → ×'])
print('含´题数',len(ids))
