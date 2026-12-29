import sqlite3, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('=== 同卷 737485')
for r in cur.execute('select id,seq,qtype,stem,answer from questions where resource_id=737485 order by seq'):
    print(r[1],r[0],r[2],'| S:',re.sub(r"\s+"," ",(r[3] or ""))[:60],'| A:',re.sub(r"\s+"," ",(r[4] or ""))[:44])
print('=== 全库：题干无小问、答案有多小问')
n=0; ex=[]
q="""select q.id,q.resource_id,q.stem,q.answer,q.analysis from questions q where q.pickable=1
 and (q.answer like '%（1）%' or q.answer like '%(1)%' or q.answer like '%1）%')
 and q.stem not like '%（1%' and q.stem not like '%(1%' and q.stem not like '%①%'"""
tot=0
for qid,rid,stem,ans,ana in c.execute(q):
    tot+=1
    if len(re.sub(r'\s','',stem or ''))<=90 and (ana or '').count('（')>=2:
        n+=1
        if len(ex)<8: ex.append((qid,rid,re.sub(r'\s+',' ',stem or '')[:50]))
print('候选',tot,'其中短题干',n)
for e in ex: print(' ',e)
