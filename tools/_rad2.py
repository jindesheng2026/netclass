import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
KW=re.compile(r'化简|求值|二次根式|算术平方根|根号|开平方')
BAD=re.compile(r'化简比|各比|下面各比|脱式|竖式|口算|直接写得数|比是|比值')
GAP=re.compile(r'\d\s{1,4}\d')
rows=c.execute("select q.id,q.resource_id,q.seq,r.subject,q.stem from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject in ('数学','物理') and q.qtype in ('solve','fill','choice')")
res=[]
for r in rows:
    s=r['stem'] or ''
    if len(s)<12 or '√' in s or '【IMG' in s: continue
    if not KW.search(s) or BAD.search(s): continue
    if GAP.search(s): res.append(r)
print("根式疑似塌陷:",len(res),"题 /",len(set(r['resource_id'] for r in res)),"卷")
for r in res[:8]:
    print("#%d 卷%d %r"%(r['id'],r['resource_id'],(r['stem'] or '')[:110]))
