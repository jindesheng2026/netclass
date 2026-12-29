# -*- coding: utf-8 -*-
import sqlite3, re, csv
from collections import Counter
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
cur.execute("update questions set cond_bad=0,cond_reason=NULL where id=1942111"); c.commit()
OP_EQ=re.compile(r'[-+×÷]\s*=\s*[0-9a-zA-Z（(]')
EQ_COMMA=re.compile(r'=\s*[，,；;]')
FEN=re.compile(r'分式\s*[中，,的]')
rows=[]; 
for qid,rid,stem in cur.execute("select id,resource_id,coalesce(stem,'') from questions where pickable=1 or id=1942111"):
    s=stem; hit=[]
    if OP_EQ.search(s): hit.append('op_eq')
    if EQ_COMMA.search(s): hit.append('eq_comma')
    if FEN.search(s) and 'IMG' not in s and '/' not in s and '√' not in s: hit.append('fen_blank')
    if hit: rows.append((qid,rid,','.join(hit),re.sub(r'\s+',' ',s)[:70]))
cnt=Counter(int(r[1]) for r in rows)
tot=dict(cur.execute('select id,question_count from resources').fetchall())
lv=Counter()
for rid,n in cnt.items():
    tc=tot.get(rid) or 0
    if n>=3 and tc and n/tc>=0.25: lv['A']+=1
    elif n>=2: lv['B']+=1
    else: lv['C']+=1
print('题级',len(rows),'卷',len(cnt),'分级',dict(lv))
with open(r'E:\jin\netclass\data\export\分式塌陷_候选_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','命中模式','题干前70']); w.writerows(rows)
