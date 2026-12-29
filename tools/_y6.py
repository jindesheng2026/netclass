import sqlite3, re, csv
from collections import Counter
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
pua={}
for r in csv.reader(open(r'E:\jin\netclass\data\export\PDF公式层扫描_20261205.csv',encoding='utf-8-sig')):
    if r and r[0].isdigit(): pua[int(r[0])]=float(r[6] or 0)
T1=re.compile(r'(?<![\dA-Za-z])3\s+\d{1,5}(?![\d.,])')
KW=re.compile(r'计算器|开方|立方根|算术平方根|√|≈|根号')
rows=[]
for qid,rid,stem in cur.execute("""select q.id,q.resource_id,coalesce(q.stem,'') from questions q
   join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学' and q.stem like '%3 %'"""):
    if not T1.search(stem) or not KW.search(stem): continue
    rows.append((qid,rid,pua.get(rid,0),re.sub(r'\s+',' ',stem)[:70]))
cnt=Counter(r[1] for r in rows); tot=dict(cur.execute('select id,question_count from resources').fetchall())
print('命中',len(rows),'卷',len(cnt))
lv=Counter(); aq=0
for rid,n in cnt.items():
    tc=tot.get(rid) or 0
    if n>=3 and tc and n/tc>=0.25: lv['A']+=1; aq+=n
    elif n>=2: lv['B']+=1
    else: lv['C']+=1
print('分级',dict(lv),'A级命中题',aq)
for r in rows[:10]: print(' ',r[0],r[1],r[2],'|',r[3])
with open(r'E:\jin\netclass\data\export\根号丢失_候选_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','PUA%','题干前70']); w.writerows(rows)
