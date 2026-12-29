import sqlite3,csv,os,collections,random
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.qtype,
  substr(replace(q.stem,char(10),' '),1,80), replace(q.answer,char(10),' '),
  length(trim(q.answer)), q.pickable, coalesce(q.options,'[]'), coalesce(q.opts_bad,0), r.path, r.ext
  from questions q join resources r on r.id=q.resource_id
  where coalesce(q.has_answer,0)=0 and length(trim(coalesce(q.answer,'')))>0
  and length(trim(q.answer))<=3 and trim(q.answer) glob '[0-9./+-]*'""").fetchall()
print('B1 全库',len(rows))
pool=[r for r in rows if r[10]==1]
print('B1 池内',len(pool),'涉及卷',len({r[1] for r in pool}))
print('题型分布',collections.Counter(r[6] for r in pool).most_common())
print('学段分布',collections.Counter(r[3] for r in pool).most_common())
out=r'E:\jin\netclass\data\export\答案未标记_白名单候选_20261205.csv'
os.makedirs(os.path.dirname(out),exist_ok=True)
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题型','题干前80','答案','答案长','可挑','选项','选项坏','路径','扩展名'])
    for r in pool: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8],r[9],r[10],r[11],r[12],r[13],r[14]])
print('白名单候选 ->',out)
# 抽样：按卷去重随机取 12
byres={}
for r in pool: byres.setdefault(r[1],[]).append(r)
random.seed(7)
picks=random.sample(list(byres),min(12,len(byres)))
print('--- 抽样 12 卷 ---')
for rid in picks:
    r=byres[rid][0]
    print(rid,'|',r[2][:30],'|',r[3],r[4],r[5],'|',r[6],'| ans=',repr(r[8]),'| stem=',r[7][:50],'|',r[13][-40:])
