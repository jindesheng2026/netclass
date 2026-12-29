import sqlite3,re,csv,os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
print('=== 卷 738486 现有 25 题')
for r in cur.execute("select seq,qtype,substr(replace(stem,char(10),' '),1,60),substr(coalesce(options,''),1,70),answer,pickable from questions where resource_id=738486 order by seq"):
    has_root='√' in ((r[2] or '')+(r[3] or ''))
    print(' %2d %s root=%s | %s | %s | ans=%s' % (r[0],r[1],has_root,r[2],r[3][:50],r[4]))
print()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.options,q.pickable
  from questions q join resources r on r.id=q.resource_id
  where (q.stem like '%二次根式%' or q.stem like '%最简二次根式%' or q.stem like '%同类二次根式%')""").fetchall()
susp=[]
for r in rows:
    s=(r[6] or '')+(r[7] or '')
    if '√' in s or '【IMG' in s or '【FIG' in s: continue
    susp.append(r)
print('含"二次根式"且文字里没 √ 的题：',len(susp),'卷',len({r[1] for r in susp}),'池内',sum(1 for r in susp if r[8]==1))
print('卷名 top:',[x for x in __import__('collections').Counter(r[2] for r in susp).most_common(8)])
for r in susp[:10]:
    print(' #%s %s | %s || %s' % (r[0],r[3],re.sub(r'\s+',' ',r[6] or '')[:56],(r[7] or '')[:60]))
out=r'E:\jin\netclass\data\export\二次根式_根号丢失_待核_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题干','选项','答案','可挑'])
    for r in susp: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],re.sub(r'\s+',' ',r[6] or ''),(r[7] or '')[:200],cur.execute("select answer from questions where id=?",(r[0],)).fetchone()[0],r[8]])
print('清单 ->',out)
