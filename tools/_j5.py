import sqlite3,re,csv,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.seq,q.qtype,q.stem,q.answer,q.analysis,q.pickable
  from questions q join resources r on r.id=q.resource_id where length(coalesce(q.analysis,''))>80""").fetchall()
print('有解析(>80字)题',len(rows))
NUM=re.compile(r'(?m)^\s*(\d{1,2})\s*[．.、]\s*\S')
susp=[]
for r in rows:
    ana=r[10] or ''
    nums=[int(m.group(1)) for m in NUM.finditer(ana)]
    # 解析里出现两个及以上「题号．」且不是连续的步骤编号
    if len(nums)>=2 and len(set(nums))>=2: susp.append((r,nums))
print('解析含多题号（疑串题）',len(susp),'卷',len({x[0][1] for x in susp}),'池内',sum(1 for x in susp if x[0][11]==1))
print('--- 抽样 12')
for r,nums in susp[:12]:
    print(' #%s 卷%s %s %s | nums=%s | %s' % (r[0],r[1],r[3],r[4],nums[:6],re.sub(r'\s+',' ',r[10] or '')[:100]))
out=r'E:\jin\netclass\data\export\解析串题_待核_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题号序列','题干前60','答案','解析前200','可挑'])
    for r,nums in susp: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],'|'.join(map(str,nums[:8])),re.sub(r'\s+',' ',(r[8] or ''))[:60],(r[9] or '')[:60],re.sub(r'\s+',' ',(r[10] or ''))[:200],r[11]])
print('清单 ->',out)
# 738324 该卷情况
print()
print('=== 卷 738324 全卷')
for r in cur.execute("select seq,qtype,substr(replace(stem,char(10),' '),1,40),substr(coalesce(answer,''),1,30),length(coalesce(analysis,'')),pickable from questions where resource_id=738324 order by seq"):
    print(' %2d %-6s %s | ans=%s | ana=%d | pick=%d' % r)
