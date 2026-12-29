import sys, json, sqlite3, random
sys.path.insert(0,r'E:\jin\netclass\tools')
from mark_opt_row import judge, net
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
op=c.execute('select options from questions where id=990836').fetchone()[0]
print('990836 判定:', judge(json.loads(op)))
rows=c.execute("""SELECT q.id,q.options FROM questions q JOIN resources r ON r.id=q.resource_id
  WHERE r.subject='数学' AND r.grade LIKE '%年级' AND r.dup_of IS NULL AND COALESCE(r.internal_only,0)=0
    AND q.qtype IN ('multi','choice') AND COALESCE(q.opts_bad,0)=0 AND q.has_answer=1""").fetchall()
band=[]
for i,o in rows:
    try: ol=json.loads(o or '[]')
    except: continue
    if not ol or len(ol)<3: continue
    ok,_=judge(ol)
    if ok:
        mx=max(net(x) for x in ol)
        if 80<mx<=95: band.append((i,ol,mx))
random.seed(7)
print('\n=== 80–95 字（最临界）抽样 6 条 ===')
for i,ol,mx in random.sample(band,min(6,len(band))):
    long=[x for x in ol if net(x)==mx][0]
    print('[%d] %d字 选项数%d: %s' % (i,mx,len(ol),str(long)[:100]))
