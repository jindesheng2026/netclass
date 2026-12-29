# -*- coding: utf-8 -*-
import sqlite3, csv, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
n=cur.execute("update questions set pickable=0,cond_bad=1,cond_reason='字母层丢失-整卷(FFFD21.7%)' where resource_id=737858").rowcount
c.commit()
with open(r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv','a',newline='',encoding='utf-8-sig') as f:
    csv.writer(f).writerow([737858,'整卷出池(%d题)'%n,'pickable=0','','FFFD 21.75%，三角形名与点名全丢'])
print('737858 出池',n)
# 统计 FFFD>5% 卷
ff={}
for r in csv.reader(open(r'E:\jin\netclass\data\export\PDF公式层扫描_20261205.csv',encoding='utf-8-sig')):
    if r and r[0].isdigit(): ff[int(r[0])]=float(r[7] or 0)
hi=[(rid,v) for rid,v in ff.items() if v>5.0]
print('FFFD>5% 卷',len(hi))
q=cur.execute("select count(*) from questions where pickable=1 and resource_id in (%s)"%','.join(str(r) for r,_ in hi)).fetchone()[0] if hi else 0
print('其中在池题',q)
# "在 中"（缺三角形名）
P=re.compile(r'在\s*[，,]?\s*中')
m=0; ex=[]
for qid,rid,stem in cur.execute("select q.id,q.resource_id,coalesce(q.stem,'') from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'"):
    if P.search(stem):
        m+=1
        if len(ex)<6: ex.append((qid,rid,re.sub(r'\s+',' ',stem)[:56]))
print('在 中 命中',m)
for e in ex: print(' ',e)
