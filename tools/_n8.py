import sqlite3,re,csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,q.stem,q.qtype,q.pickable,r.name,r.stage,r.grade,r.subject
 from questions q join resources r on r.id=q.resource_id
 where length(trim(coalesce(q.stem,'')))<32""").fetchall()
print('短题干(<32字):',len(rows))
kw=re.compile(r'新教材|本试卷|试卷|注意事项|考试时间|满分|答题|姓名|班级|学号|共\s*\d+\s*分|页|范围|第.章')
ask=re.compile(r'____|（\s*）|\(\s*\)|\?|？|求|计算|证明|解|判断|选择|填')
hit=[r for r in rows if kw.search(r[2] or '') and not ask.search(r[2] or '')]
print('卷首/说明类误入库:',len(hit),'卷',len({x[1] for x in hit}),'池内',sum(1 for x in hit if x[4]==1))
for r in hit[:12]: print(' #%s 卷%s | %s' % (r[0],r[1],re.sub(r'\s+',' ',r[2] or '')[:50]))
out=r'E:\jin\netclass\data\export\卷首说明误入库_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题干','题型','可挑'])
    for r in hit: w.writerow([r[0],r[1],r[5],r[6],r[7],r[8],re.sub(r'\s+',' ',r[2] or '')[:100],r[3],r[4]])
print('->',out)
