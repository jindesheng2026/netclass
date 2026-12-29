import sqlite3,re,csv,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,q.seq,q.stem,q.answer,q.pickable,r.name,r.stage,r.grade,r.subject
  from questions q join resources r on r.id=q.resource_id
  where length(trim(coalesce(q.answer,'')))>=10 and q.has_answer=1""").fetchall()
byres=collections.defaultdict(list)
for r in rows: byres[r[1]].append(r)
def norm(s): return re.sub(r'\s+','',s or '')
hits=[]
for rid,rs in byres.items():
    if len(rs)<2: continue
    keys={}
    for r in rs:
        s=norm(r[3])
        if len(s)>=12: keys.setdefault(s[:12],[]).append(r)
    for r in rs:
        a=norm(r[4])
        if len(a)<12: continue
        for k,owners in keys.items():
            if k in a and all(o[0]!=r[0] for o in owners):
                hits.append((r,owners[0])); break
print('答案里含别的题的题干开头：',len(hits),'卷',len({x[0][1] for x in hits}),'池内',sum(1 for x in hits if x[0][5]==1))
for r,o in hits[:10]:
    print(' #%s(seq%s) 卷%s | ans=%s ... ← 是 seq%s 的题干' % (r[0],r[2],r[1],re.sub(r'\s+',' ',r[4] or '')[:40],o[2]))
out=r'E:\jin\netclass\data\export\答案错挂_跨题_20261205.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','本题seq','答案前80','答案实际属于seq','那题题干前60','可挑'])
    for r,o in hits: w.writerow([r[0],r[1],r[6],r[7],r[8],r[9],r[2],re.sub(r'\s+',' ',r[4] or '')[:80],o[2],re.sub(r'\s+',' ',o[3] or '')[:60],r[5]])
print('清单 ->',out)
print('涉及卷:',sorted({x[0][1] for x in hits})[:20])
