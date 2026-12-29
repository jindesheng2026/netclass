# -*- coding: utf-8 -*-
import csv, sqlite3
from collections import Counter
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=[r for r in list(csv.reader(open(r'E:\jin\netclass\data\export\分式塌陷_候选_20261205.csv',encoding='utf-8-sig')))[1:] if r]
cnt=Counter(int(r[1]) for r in rows)
tot=dict(cur.execute('select id,question_count from resources').fetchall())
name=dict((r[0],r[1]) for r in cur.execute('select id,name from resources').fetchall())
A=[rid for rid,n in cnt.items() if n>=3 and tot.get(rid) and n/tot[rid]>=0.25]
out=[]; nq=0
for rid in A:
    k=cur.execute('select count(*) from questions where resource_id=?',(rid,)).fetchone()[0]
    nq+=k
    out.append((rid, name.get(rid,''), k, '分式/方程组结构塌陷(命中%d/%d)'%(cnt[rid],tot[rid])))
    cur.execute("update questions set pickable=0,cond_bad=1,cond_reason='分式塌陷-结构不可读' where resource_id=?",(rid,))
c.commit()
with open(r'E:\jin\netclass\data\export\整卷出池_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    csv.writer(f).writerows(out)
print('A级卷',len(out),'题',nq)
