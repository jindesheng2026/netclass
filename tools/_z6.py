# -*- coding: utf-8 -*-
import sqlite3, csv
from collections import defaultdict
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select resource_id,id,trim(answer) a from questions
 where pickable=1 and length(trim(coalesce(answer,'')))>=10""").fetchall()
g=defaultdict(list)
for rid,qid,a in rows: g[(rid,a)].append(qid)
dup={k:v for k,v in g.items() if len(v)>=2}
ids=[]; rec=[]
for (rid,a),v in dup.items():
    ids+=v
    for q in v: rec.append((q,rid,a[:60]))
for q in ids:
    cur.execute("update questions set pickable=0,cond_bad=1,cond_reason='同卷答案重复-错挂' where id=?",(q,))
c.commit()
with open(r'E:\jin\netclass\data\export\答案错挂_同卷重复_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','重复答案']); w.writerows(rec)
print('出池',len(ids),'组',len(dup),'卷',len({k[0] for k in dup}))
