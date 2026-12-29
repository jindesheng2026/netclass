import csv, sqlite3, re
from collections import Counter
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\分式塌陷_候选_20261205.csv',encoding='utf-8-sig')))[1:]
rows=[r for r in rows if r and 'empty_paren' not in r[2]]
cnt=Counter(int(r[1]) for r in rows)
tot=dict(cur.execute('select id,question_count from resources').fetchall())
lv=Counter()
for rid,n in cnt.items():
    tc=tot.get(rid) or 0
    if n>=3 and tc and n/tc>=0.25: lv['A']+=1
    elif n>=2: lv['B']+=1
    else: lv['C']+=1
print('题级候选',len(rows),'卷',len(cnt),'分级',dict(lv))
A=[rid for rid,n in cnt.items() if n>=3 and tot.get(rid) and n/tot[rid]>=0.25]
print('A级卷题数合计',sum(tot[r] for r in A))
print('池', cur.execute('select count(*),sum(has_answer) from questions where pickable=1').fetchone())
