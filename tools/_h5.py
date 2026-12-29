import sqlite3,re,csv,os
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.options,q.answer,q.pickable
  from questions q join resources r on r.id=q.resource_id where q.stem like '%不等式组%'""").fetchall()
OP=re.compile(r'[<>≤≥＜＞]')
susp=[]
for r in rows:
    s=r[6] or ''
    if '【IMG' in s or '【FIG' in s: continue
    body=s
    if len(OP.findall(body))<2: susp.append((r,len(OP.findall(body))))
print('文字题干（无图）含不等式组', sum(1 for r in rows if '【IMG' not in (r[6] or '') and '【FIG' not in (r[6] or '')))
print('其中不等号<2',len(susp),'卷',len({r[0][1] for r in susp}),'池内',sum(1 for r,_ in susp if r[0][9]==1))
for r,n in susp[:14]:
    print(' #%s 卷%s %s %s | n=%d | %s' % (r[0],r[1],r[3],r[4],n,re.sub(r'\s+',' ',r[6] or '')[:88]))
