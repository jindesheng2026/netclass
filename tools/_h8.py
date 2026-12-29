import sqlite3,re,csv,os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.options,q.answer,q.pickable
  from questions q join resources r on r.id=q.resource_id where q.stem like '%不等式组%'""").fetchall()
A=re.compile(r'(?<![该这个上述原某则])不等式组\s+(?:的\s*)?解集')
hits=[]
for r in rows:
    s=re.sub(r'[ \t\u3000]+',' ',r[6] or '')
    if A.search(s): hits.append(r)
print('判据A（不等式组+空白+解集，排除该/这个）：',len(hits),'卷',len({r[1] for r in hits}),'池内',sum(1 for r in hits if r[9]==1))
for r in hits[:22]:
    print(' #%s 卷%s %s %s | %s' % (r[0],r[1],r[3],r[4],re.sub(r'\s+',' ',r[6] or '')[:86]))
out=r'E:\jin\netclass\data\export\不等式组_题干丢条件_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题干','选项','答案','可挑'])
    for r in hits: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],re.sub(r'\s+',' ',r[6] or ''),(r[7] or '')[:160],r[8],r[9]])
print('清单 ->',out)
