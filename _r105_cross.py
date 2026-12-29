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
cross=collections.Counter(); grade=collections.Counter()
for r in rows:
    d=con.execute("SELECT stem,answer FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    if not d: continue
    st,an=d['stem'] or '',d['answer'] or ''
    sb=sum(c in BAD for c in st)
    L='L1干净' if ans_clean(an) else ('L2坏码' if sb>=3 else 'L3其他')
    cross[(r['桶'],L)]+=1
    grade[r['年级']]+=1
print('桶 × 分层:')
buckets=sorted({k[0] for k in cross})
for b in buckets:
    print(f"  {b}: L1={cross[(b,'L1干净')]} L2={cross[(b,'L2坏码')]} L3={cross[(b,'L3其他')]}")
print('\n年级',dict(grade))
con.close()
