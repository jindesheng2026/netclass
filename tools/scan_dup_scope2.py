import sqlite3, re, hashlib, json
from collections import defaultdict
c=sqlite3.connect("data/app.db"); c.row_factory=sqlite3.Row
rows=c.execute("select resource_id,stem from questions order by resource_id,seq").fetchall()
def norm(s):
    s=re.sub(r'【(?:IMG|FIG):[^】]*】','',s or '')
    return re.sub(r'[\s\W_]+','',s)
sets=defaultdict(set); cnt=defaultdict(int)
for r in rows:
    n=norm(r['stem'])
    if len(n)>=6:
        sets[r['resource_id']].add(hashlib.md5(n.encode()).hexdigest()); cnt[r['resource_id']]+=1
print("有题卷 %d，题数中位 %d" % (len(sets), sorted(cnt.values())[len(cnt)//2]))
# 粗分：题数 + 前两题哈希
buck=defaultdict(list)
for rid,s in sets.items():
    if len(s)<3: continue
    h=sorted(s)[:2]
    buck[(len(s),h[0],h[1])].append(rid)
cand=[v for v in buck.values() if len(v)>1]
print("粗分候选组 %d，涉及 %d 卷" % (len(cand), sum(len(v) for v in cand)))
meta={r['id']:dict(r) for r in c.execute("select id,name,path,stage,grade,subject,question_count,dup_of,size from resources")}
ans=dict(c.execute("select resource_id,count(*) from questions where trim(answer)!='' group by 1").fetchall())
def jac(a,b):
    i=len(a&b); return i/float(len(a|b))
pairs=[]; suspicious=[]
for v in cand:
    for i in range(len(v)):
        for j in range(i+1,len(v)):
            a,b=v[i],v[j]
            s=jac(sets[a],sets[b])
            if s>=0.90: pairs.append((a,b,s))
            elif s>=0.60: suspicious.append((a,b,s))
print("Jaccard≥0.90 的重复对: %d" % len(pairs))
print("0.60–0.90 需人工看一眼的近似对: %d" % len(suspicious))
# 归并成组
par={}
def find(x):
    par.setdefault(x,x)
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for a,b,s in pairs:
    ra,rb=find(a),find(b)
    if ra!=rb: par[rb]=ra
grp=defaultdict(list)
for x in list(par): grp[find(x)].append(x)
real=[]; pair=0
for g in grp.values():
    roots={meta[r]['dup_of'] for r in g if meta[r]['dup_of']}
    free=[r for r in g if not meta[r]['dup_of'] and r not in roots]
    wa=[r for r in free if ans.get(r,0)>0]; na=[r for r in free if ans.get(r,0)==0]
    if len(wa)>1: real.append(wa)
    if len(na)>1: real.append(na)
    if len(free) and len(wa)<=1 and len(na)<=1: pair+=1
print("重复组 %d，其中学生版/教师版配对 %d 组" % (len(grp), pair))
print("真漏判组 %d，应补标 dup %d 卷" % (len(real), sum(len(x)-1 for x in real)))
json.dump([[r for r in x] for x in real], open('data/_dup_real.json','w',encoding='utf-8'))
print("\n== 样本 ==")
for g in real[:6]:
    print("\n-- %d 卷 --" % len(g))
    for rid in g[:4]:
        m=meta[rid]
        print("   #%-6d %-42s %-3s%s 题%-3d 答%-3d %.2fMB dup=%s" % (rid, m['name'][:40], m['stage'] or '?', m['subject'] or '?', m['question_count'] or 0, ans.get(rid,0), (m['size'] or 0)/1048576, m['dup_of']))
