import sqlite3,re,csv,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.stem,q.options,q.pickable,q.qtype
  from questions q join resources r on r.id=q.resource_id where r.subject='数学'""").fetchall()
ANS=re.compile(r'（\s*）|\(\s*\)|（　）|_{2,}|＿{2,}')
susp=[]
for r in rows:
    s=(r[6] or '')+(r[7] or '')
    if '√' in s or '【IMG' in s or '【FIG' in s: continue
    if not re.search(r'二次根式|根式|平方根|算术平方根|立方根', s): continue
    if not ANS.search(r[6] or ''): continue
    if len(re.sub(r'\s+','',r[6] or ''))<10: continue
    susp.append(r)
print('题级：根式题+带作答位+无√ →',len(susp),'卷',len({r[1] for r in susp}),'池内',sum(1 for r in susp if r[8]==1))
print('卷名 top10',collections.Counter(r[2] for r in susp).most_common(10))
for r in susp[:8]:
    print(' #%s %s | %s || %s' % (r[0],r[3],re.sub(r'\s+',' ',r[6] or '')[:58],(r[7] or '')[:56]))
byres=collections.defaultdict(list)
for r in rows: byres[r[1]].append(r)
whole=[]
for rid,rs in byres.items():
    if len(rs)<8: continue
    txt=''.join((r[6] or '')+(r[7] or '') for r in rs)
    if '√' in txt: continue
    if not re.search(r'二次根式|根式',(rs[0][2] or '')): continue
    if sum(1 for r in rs if re.search(r'二次根式|根式',(r[6] or '')+(r[7] or '')))<3: continue
    whole.append((rid,rs[0][2],rs[0][3],rs[0][4],len(rs),sum(1 for r in rs if r[8]==1)))
print()
print('卷级：卷名含根式+整卷无√+≥8题 →',len(whole),'卷，题',sum(x[4] for x in whole),'池内题',sum(x[5] for x in whole))
for w in whole[:14]: print('  %s | %s | %s %s | %d题 池内%d' % (w[0],(w[1] or '')[:44],w[2],w[3],w[4],w[5]))
out=r'E:\jin\netclass\data\export\根式_整卷根号丢失_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['卷id','卷名','学段','年级','题数','池内题数'])
    w.writerows(whole)
print('清单 ->',out)
