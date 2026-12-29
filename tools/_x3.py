import sqlite3, re, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
PATS={
 'op_eq': r'[-+×÷]\s*=\s*[0-9a-zA-Z（(]',
 'eq_punct': r'=\s*[，,．.；;]',
 'empty_paren': r'[（(]\s*[)）]',
 'div_paren': r'÷\s*[（(]',
 'fen_blank': r'分式\s*[中，,的有]',
}
cnt={k:0 for k in PATS}; vol={k:set() for k in PATS}
rows=[]
for qid,rid,stem in cur.execute("select id,resource_id,coalesce(stem,'') from questions where pickable=1"):
    hit=[k for k,p in PATS.items() if re.search(p,stem)]
    if not hit: continue
    for k in hit: cnt[k]+=1; vol[k].add(rid)
    rows.append((qid,rid,','.join(hit),re.sub(r'\s+',' ',stem)[:70]))
print({k:(cnt[k],len(vol[k])) for k in PATS})
print('任一命中题数',len(rows),'涉及卷',len({r[1] for r in rows}))
from collections import Counter
cv=Counter(r[1] for r in rows)
print('卷内命中>=3 的卷数',sum(1 for v in cv.values() if v>=3),'合计题',sum(v for v in cv.values() if v>=3))
with open(r'E:\jin\netclass\data\export\分式塌陷_候选_20261205.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题id','卷id','命中模式','题干前70']); w.writerows(rows)
