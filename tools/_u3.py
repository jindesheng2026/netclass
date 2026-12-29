import sqlite3, csv, json, re, os
src=r'E:\jin\netclass\data\export\PDF公式层扫描_20261205.csv'
rows=list(csv.DictReader(open(src,encoding='utf-8-sig')))
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
def judge(rid):
    qs=cur.execute("select qtype,stem,options,analysis from questions where resource_id=?",(rid,)).fetchall()
    if not qs: return None
    ch=[q for q in qs if q[0]=='choice']
    broken=0; collapse=0; weird=0
    for qt,stem,opt,ana in qs:
        s=stem or ''
        a=s.count('（')+s.count('('); b=s.count('）')+s.count(')')
        if a!=b: broken+=1
        if re.search(r'[\u4e00-\u9fa5]°\s|°\s*[\u4e00-\u9fa5]', s): weird+=1
        if qt=='choice':
            try: o=json.loads(opt or '[]')
            except Exception: o=[]
            if len(o)<3 or any(len((x or '').strip())<1 for x in o): collapse+=1
    n=len(qs)
    return dict(n=n,ch=len(ch),broken=broken,collapse=collapse,weird=weird,
                badrate=(broken+collapse+weird)/max(1,n))
out=[]
for r in rows:
    try:
        pua=float(r['PUA占比%'] or 0); fffd=float(r['FFFD占比%'] or 0)
    except Exception: continue
    if not (pua>1 or fffd>0.5): continue
    j=judge(r['卷id'])
    if not j: continue
    lvl='A' if j['badrate']>=0.2 else ('B' if j['badrate']>0 else 'C')
    out.append((lvl, r['卷id'], r['卷名'], r['年级'], r['学科'], j['n'], j['broken'], j['collapse'], j['weird'], r['PUA占比%'], r['FFFD占比%']))
from collections import Counter
cnt=Counter(x[0] for x in out); qc=Counter()
for x in out: qc[x[0]]+=x[5]
print('命中卷', len(out), '分级', dict(cnt), '题数按级', dict(qc))
p=r'E:\jin\netclass\data\export\公式失效卷_分级_20261205.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['级别','卷id','卷名','年级','学科','题数','题干断裂','选项塌陷','题干乱插°','PUA%','FFFD%'])
    w.writerows(sorted(out,key=lambda x:(x[0],-x[5])))
print('->',p)
for x in sorted([y for y in out if y[0]=='A'],key=lambda y:-y[5])[:6]: print(' A',x[1],x[2][:44],'题',x[5],'断裂',x[6],'塌陷',x[7],'乱插',x[8])
