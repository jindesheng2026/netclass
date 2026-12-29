# -*- coding: utf-8 -*-
import sqlite3, re, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
TRI=re.compile(r'(?<![A-Za-z△])V\s+([A-Z]{3})(?![A-Za-z])')
rows=cur.execute("""select q.id,coalesce(q.stem,''),coalesce(q.options,'[]'),coalesce(q.analysis,'')
   from questions q join resources r on r.id=q.resource_id
   where q.pickable=1 and r.subject='数学'""").fetchall()
rec=[]; n=0
for qid,stem,opts,ana in rows:
    if 'V' not in stem and 'V' not in opts and 'V' not in ana: continue
    ns=TRI.sub(r'△\1',stem); no=TRI.sub(r'△\1',opts); na=TRI.sub(r'△\1',ana)
    if (ns,no,na)!=(stem,opts,ana):
        cur.execute('update questions set stem=?,options=?,analysis=? where id=?',(ns,no,na,qid))
        n+=1; rec.append((qid,'V→△',re.sub(r'\s+',' ',stem)[:40],re.sub(r'\s+',' ',ns)[:40]))
c.commit()
with open(r'E:\jin\netclass\data\export\三角符号V改△_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','动作','原','新']); w.writerows(rec)
print('V→△ 已改',n)
print('残留', cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学' and q.stem like '%V ABC%'").fetchone(), cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学' and q.stem like '%△ABC%'").fetchone())
