# -*- coding: utf-8 -*-
import sqlite3, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
ff={}
for r in csv.reader(open(r'E:\jin\netclass\data\export\PDF公式层扫描_20261205.csv',encoding='utf-8-sig')):
    if r and r[0].isdigit(): ff[int(r[0])]=float(r[7] or 0)
hi=[rid for rid,v in ff.items() if v>5.0]
rows=cur.execute("select resource_id,count(*) from questions where pickable=1 and resource_id in (%s) group by 1"%','.join(map(str,hi))).fetchall()
tot=sum(n for _,n in rows)
cur.execute("update questions set pickable=0,cond_bad=1,cond_reason='FFFD高占比整卷出池' where pickable=1 and resource_id in (%s)"%','.join(map(str,hi)))
c.commit()
name=dict(cur.execute('select id,name from resources').fetchall())
with open(r'E:\jin\netclass\data\export\整卷出池_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    for rid,n in rows: w.writerow([rid,name.get(rid,''),n,'FFFD%.2f%%>5%%'%ff[rid]])
print('FFFD>5% 卷',len(hi),'有池内题的卷',len(rows),'出池题',tot)
