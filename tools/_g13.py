import sqlite3,re,csv,os,random
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.resource_id,r.name,r.stage,r.grade,r.subject,q.qtype,q.stem,q.answer,q.analysis
  from questions q join resources r on r.id=q.resource_id
  where q.pickable=1 and coalesce(q.has_answer,0)=0 and length(trim(q.answer))>0
  and length(trim(q.answer))<=3 and trim(q.answer) glob '[0-9./+-]*'""").fetchall()
def words(s): return set(re.findall(r'[\u4e00-\u9fff]{2,}', s or ''))
MULTI=re.compile(r'[（(]\s*[1-9]\s*[）)]|求证|证明|取值范围|画出|作图|写出.{0,6}过程')
ok=[];skip=[]
for r in rows:
    qid,res,name,stage,grade,sub,qtype,stem,ans,ana=r
    a=(ans or '').strip().rstrip('．。.'); ana=ana or ''; s=re.sub(r'\s+',' ',stem or '')
    if MULTI.search(s): skip.append((r,'多小问/证明')); continue
    if re.search(r'\s',a) or not re.fullmatch(r'-?\d+(\.\d+)?|-?\d+/\d+',a): skip.append((r,'答案非单一数值(%s)'%a)); continue
    if not ana.strip(): skip.append((r,'无解析')); continue
    if not re.search(r'(?:故|所以|答案[:：是为]?|＝|=)\s*'+re.escape(a)+r'(?![\d.])', ana): skip.append((r,'解析未印证')); continue
    w=words(s)
    if w and not (w & words(ana)): skip.append((r,'题干/解析无共同词')); continue
    ok.append(r)
print('严格可回补',len(ok),'卷',len({r[1] for r in ok}))
import collections
print('跳过原因',collections.Counter(x[1].split('(')[0] for x in skip).most_common())
d=r'E:\jin\netclass\data\export'
with open(os.path.join(d,'答案未标记_可回补_严格_20261205.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','卷名','学段','年级','学科','题型','题干','答案','解析前200'])
    for r in ok: w.writerow([r[0],r[1],r[2],r[3],r[4],r[5],r[6],re.sub(r'\s+',' ',r[7] or ''),r[8],re.sub(r'\s+',' ',(r[9] or '')[:200])])
random.seed(11)
print('--- 抽验 18 ---')
for i,r in enumerate(random.sample(ok,min(18,len(ok))),1):
    print('%2d. #%s ans=%s | %s' % (i,r[0],r[8],re.sub(r'\s+',' ',r[7] or '')[:78]))
    print('    A:',re.sub(r'\s+',' ',(r[9] or '')[:90]))
