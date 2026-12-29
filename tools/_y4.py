import sqlite3, re, csv
from collections import Counter
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
T1=re.compile(r'(?<![\dA-Za-z])3\s+\d{1,5}(?![\d.,])')
KW=re.compile(r'计算|求|比较|开方|立方根|平方根|≈|计算器|值')
rows=[]
for qid,rid,subj,stem in cur.execute("""select q.id,q.resource_id,r.subject,coalesce(q.stem,'') from questions q
   join resources r on r.id=q.resource_id
   where q.pickable=1 and r.subject='数学' and q.stem like '%3 %'"""):
    m=T1.search(stem)
    if not m: continue
    if not KW.search(stem): continue
    rows.append((qid,rid,re.sub(r'\s+',' ',stem)[:70]))
print('命中',len(rows),'卷',len(set(r[1] for r in rows)))
cnt=Counter(r[1] for r in rows); tot=dict(cur.execute('select id,question_count from resources').fetchall())
print('卷内>=3',sum(1 for v in cnt.values() if v>=3),'题',sum(v for v in cnt.values() if v>=3))
for r in rows[:10]: print(' ',r[0],r[1],'|',r[2])
with open(r'E:\jin\netclass\data\export\根号丢失_候选_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','题干前70']); w.writerows(rows)
