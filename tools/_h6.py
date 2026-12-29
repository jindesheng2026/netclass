import sqlite3,re,csv,os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.options,q.answer,q.pickable
  from questions q join resources r on r.id=q.resource_id where q.stem like '%不等式组%'""").fetchall()
OP=re.compile(r'[<>≤≥＜＞]')
susp=[]
for r in rows:
    s=r[6] or ''
    if '【IMG' in s or '【FIG' in s: continue
    n=len(OP.findall(s))
    if n<2: susp.append((r,n))
print('文字题干（无图）含不等式组 3601；其中不等号<2',len(susp),'卷',len({x[0][1] for x in susp}),'池内',sum(1 for x in susp if x[0][9]==1))
print('--- 抽样')
for r,n in susp[:14]:
    print(' #%s 卷%s %s %s | n=%d | %s' % (r[0],r[1],r[3],r[4],n,re.sub(r'\s+',' ',r[6] or '')[:88]))
out=r'E:\jin\netclass\data\export\不等式组_缺条件_待核_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','不等号数','题干','选项','答案','可挑'])
    for r,n in susp: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],n,re.sub(r'\s+',' ',r[6] or ''),(r[7] or '')[:160],r[8],r[9]])
print('清单 ->',out)
