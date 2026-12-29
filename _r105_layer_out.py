# -*- coding: utf-8 -*-
import csv, os, re, sqlite3, collections
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
BAD=set('ìíîïÄÅ£³�')
def imgs(s): return re.findall(r'【IMG:([^】]*)】',s or '')
def ans_clean(a):
    if not a or imgs(a): return False
    if any(c in BAD for c in a): return False
    if re.search(r'故选|解析|分析|详解|答案：|微信|页\s*共',a): return False
    return len(a.strip())<=20
out=[]; stat=collections.Counter()
for r in rows:
    d=con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    if not d: continue
    st,an=d['stem'] or '',d['answer'] or ''
    sb=sum(c in BAD for c in st)
    if ans_clean(an): L='L1答案干净待核'
    elif sb>=3: L='L2题干坏码答案散落'
    else: L='L3其他回源'
    stat[L]+=1
    out.append({'年级':r['年级'],'学科':r['学科'],'桶':r['桶'],'分层':L,
        '题目id':r['题目id'],'资源id':r['资源id'],'seq':r['seq'],'题型':r['题型'],
        '答案':an[:40],'题干摘要':st[:60]})
fp=os.path.join(EXP,'_r105_主清单分层_20261216.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['年级','学科','桶','分层','题目id','资源id','seq','题型','答案','题干摘要']); w.writeheader(); w.writerows(out)
print('分层',dict(stat),'导出',len(out),'->',fp)
con.close()
