import sqlite3,re,csv,os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.options,q.answer,q.pickable
  from questions q join resources r on r.id=q.resource_id where q.stem like '%不等式组%'""").fetchall()
PAT=re.compile(r'不等式组([^。；]{0,40}?)(?:的)?解集')
hits=[]
for r in rows:
    s=re.sub(r'\s+',' ',r[6] or '')
    m=PAT.search(s)
    if not m: continue
    gap=m.group(1).strip()
    if len(gap)<=2: hits.append((r,gap))
print('"不等式组"与"解集"之间空/极短：',len(hits),'卷',len({x[0][1] for x in hits}),'池内',sum(1 for x in hits if x[0][9]==1))
for r,g in hits[:20]:
    print(' #%s 卷%s %s %s | gap=%r | %s' % (r[0],r[1],r[3],r[4],g,re.sub(r'\s+',' ',r[6] or '')[:84]))
out=r'E:\jin\netclass\data\export\不等式组_题干丢条件_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','间隙','题干','选项','答案','可挑'])
    for r,g in hits: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],g,re.sub(r'\s+',' ',r[6] or ''),(r[7] or '')[:160],r[8],r[9]])
print('清单 ->',out)
