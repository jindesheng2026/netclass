import csv, sqlite3, random
from collections import Counter
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\分式塌陷_候选_20261205.csv',encoding='utf-8-sig')))[1:]
rows=[r for r in rows if r]
cnt=Counter(int(r[1]) for r in rows)
tot=dict(cur.execute('select id,question_count from resources').fetchall())
name=dict(cur.execute('select id,name from resources').fetchall())
A=[rid for rid,n in cnt.items() if n>=3 and tot.get(rid) and n/tot[rid]>=0.25]
print('A级',len(A))
random.seed(7)
for rid in random.sample(A,7):
    print('==',rid,(name.get(rid) or '')[:46],'q',tot[rid],'命中',cnt[rid])
    for r in [x for x in rows if int(x[1])==rid][:3]: print('   ',r[2],'|',r[3][:72])
