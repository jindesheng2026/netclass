import sqlite3,re,csv,os,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.qtype,q.stem,q.answer,q.analysis
  from questions q join resources r on r.id=q.resource_id
  where q.pickable=1 and coalesce(q.has_answer,0)=0 and length(trim(q.answer))>0
  and length(trim(q.answer))<=3 and trim(q.answer) glob '[0-9./+-]*'""").fetchall()
def words(s): return set(w for w in re.findall(r'[\u4e00-\u9fff]{2,}', s or ''))
ok=[];chk=[];bad=[]
for r in rows:
    qid,res,name,stage,grade,sub,qtype,stem,ans,ana=r
    a=(ans or '').strip().rstrip('．。.'); ana=ana or ''
    if not ana.strip(): chk.append((r,'无解析')); continue
    if not re.search(r'(?:故|所以|答案[:：是为]?|＝|=)\s*'+re.escape(a)+r'(?![\d.])', ana):
        chk.append((r,'解析未印证')); continue
    w=words(stem)
    if w and not (w & words(ana)):
        bad.append((r,'题干/解析无共同词-疑串位')); continue
    ok.append(r)
print('可回补',len(ok),'卷',len({r[1] for r in ok}))
print('待核',len(chk),'卷',len({r[0][1] for r in chk}))
print('疑串位',len(bad),'卷',len({r[0][1] for r in bad}))
print('疑串位样例:')
for r,why in bad[:8]: print(' ',r[0],'| ans=',repr(r[8]),'| stem=',re.sub(r'\s+',' ',(r[7] or ''))[:46],'| ana=',re.sub(r'\s+',' ',(r[9] or ''))[:46])
d=r'E:\jin\netclass\data\export'
with open(os.path.join(d,'答案未标记_可回补_20261205.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题型','题干','答案','解析前200'])
    for r in ok: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],r[6],re.sub(r'\s+',' ',r[7] or ''),r[8],re.sub(r'\s+',' ',(r[9] or '')[:200])])
with open(os.path.join(d,'答案未标记_疑串位_20261205.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题型','题干','答案','原因','解析前200'])
    for r,why in bad: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],r[6],re.sub(r'\s+',' ',r[7] or ''),r[8],why,re.sub(r'\s+',' ',(r[9] or '')[:200])])
print('CSV written')
