# -*- coding: utf-8 -*-
import sys, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select b.id,b.resource_id,b.seq,substr(b.stem,1,70),r.name from _teach3_bak b
                      join resources r on r.id=b.resource_id order by b.id""").fetchall()
    rows2=c.execute("""select b.id,b.resource_id,b.seq,substr(b.stem,1,70),r.name from _teach2_bak b
                       join resources r on r.id=b.resource_id order by b.id""").fetchall()
out=r'E:\jin\netclass\data\export\讲义伪题_出池与修复_20261214.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow(['批次','id','resource_id','seq','题干前70字','卷名'])
    for r in rows: w.writerow([u'批次A-出池',r[0],r[1],r[2],(r[3] or '').replace('\n','⏎'),r[4]])
    for r in rows2: w.writerow([u'批次B-含修复3条',r[0],r[1],r[2],(r[3] or '').replace('\n','⏎'),r[4]])
print('台账行数',len(rows)+len(rows2))
