import sqlite3,re,csv,os,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.options,q.answer,q.pickable
  from questions q join resources r on r.id=q.resource_id where q.stem like '%不等式组%'""").fetchall()
print('含"不等式组"总题',len(rows),'卷',len({r[1] for r in rows}))
OP=re.compile(r'[<>≤≥＜＞]')
susp=[]
for r in rows:
    s=r[6] or ''
    # 去掉选项/图片标记后数不等号
    body=re.sub(r'【IMG:[^】]+】','',s)
    n=len(OP.findall(body))
    if n<2: susp.append((r,n))
print('不等号<2（疑似少一条）',len(susp),'卷',len({r[0][1] for r in susp}))
print('其中池内',sum(1 for r,_ in susp if r[9]==1))
print('--- 抽样 15')
for r,n in susp[:15]:
    print(' #%s 卷%s %s %s | n=%d | %s' % (r[0],r[1],r[3],r[4],n,re.sub(r'\s+',' ',r[6] or '')[:90]))
out=r'E:\jin\netclass\data\export\不等式组_缺条件_待核_20261205.csv'
os.makedirs(os.path.dirname(out),exist_ok=True)
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','不等号数','题干','选项','答案','可挑'])
    for r,n in susp: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],n,re.sub(r'\s+',' ',r[6] or ''),(r[7] or '')[:160],r[8],r[9]])
print('清单 ->',out)
