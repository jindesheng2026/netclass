import sqlite3,re,csv,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.answer,q.analysis,q.pickable
  from questions q join resources r on r.id=q.resource_id
  where q.has_answer=1 and length(trim(coalesce(q.answer,'')))>=10""").fetchall()
print('有答案且答案≥10字',len(rows))
def norm(s): return re.sub(r'\s+','',s or '')
susp=[]
for r in rows:
    a=norm(r[7]); s=norm(r[6])
    if not a or not s: continue
    if a[:12] and a[:12] in s: susp.append((r,'答案开头在题干里')); continue
    if s[:12] and s[:12] in a: susp.append((r,'题干开头在答案里')); continue
print('答案抄题干',len(susp),'卷',len({x[0][1] for x in susp}),'池内',sum(1 for x in susp if x[0][9]==1))
print('--- 抽样 10')
for r,why in susp[:10]:
    print(' #%s 卷%s %s %s | %s | stem=%s || ans=%s' % (r[0],r[1],r[3],r[4],why,re.sub(r'\s+',' ',r[6] or '')[:44],re.sub(r'\s+',' ',r[7] or '')[:44]))
out=r'E:\jin\netclass\data\export\答案抄题干_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','判据','题干前80','答案前80','解析前80','可挑'])
    for r,why in susp: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],why,re.sub(r'\s+',' ',r[6] or '')[:80],re.sub(r'\s+',' ',r[7] or '')[:80],re.sub(r'\s+',' ',(r[8] or ''))[:80],r[9]])
print('清单 ->',out)
