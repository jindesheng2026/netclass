import csv, sqlite3, re
from collections import Counter
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
print('1942111', cur.execute('select qtype,options,answer,opts_bad,cond_bad,cond_reason,pickable from questions where id=1942111').fetchone())
rows=list(csv.reader(open(r'E:\jin\netclass\data\export\分式塌陷_候选_20261205.csv',encoding='utf-8-sig')))[1:]
rows=[r for r in rows if r and 'empty_paren' not in r[2]]
cnt=Counter(int(r[1]) for r in rows)
tot=dict(cur.execute('select id,question_count from resources').fetchall())
A=[rid for rid,n in cnt.items() if n>=3 and tot.get(rid) and n/tot[rid]>=0.25]
name=dict(cur.execute('select id,name from resources').fetchall())
import random; random.seed(1)
for rid in random.sample(A,6):
    print('==',rid,name.get(rid),'q',tot[rid],'命中',cnt[rid])
    for r in [x for x in rows if int(x[1])==rid][:3]:
        print('   ',r[2],'|',r[3][:66])
