import sqlite3, re, hashlib, json
from collections import defaultdict
c=sqlite3.connect("data/app.db"); c.row_factory=sqlite3.Row
print("读取题目…")
rows=c.execute("select resource_id,seq,stem,answer from questions order by resource_id,seq").fetchall()
print("题目 %d 行" % len(rows))
def norm(s):
    s=re.sub(r'【(?:IMG|FIG):[^】]*】','',s or '')
    s=re.sub(r'[\s\W_]+','',s)
    return s[:40]
byres=defaultdict(list); ans=defaultdict(int)
for r in rows:
    byres[r['resource_id']].append(norm(r['stem']))
    if (r['answer'] or '').strip(): ans[r['resource_id']]+=1
fp=defaultdict(list)
for rid, stems in byres.items():
    s=[x for x in stems if len(x)>=6][:5]
    if len(s)<3: continue
    fp[hashlib.md5('|'.join(s).encode()).hexdigest()].append(rid)
groups={k:v for k,v in fp.items() if len(v)>1}
print("有题卷 %d，指纹组 %d，其中多卷同指纹 %d 组、涉及 %d 卷"
      % (len(byres), len(fp), len(groups), sum(len(v) for v in groups.values())))
meta={r['id']:dict(r) for r in c.execute("select id,name,path,stage,grade,subject,parse_status,question_count,dup_of,size from resources where id in (select distinct resource_id from questions)")}
covered=0; uncovered=0
for v in groups.values():
    for rid in v[1:]:
        if meta[rid]['dup_of']: covered+=1
        else: uncovered+=1
print("其中 dup_of 已标 %d 卷，**漏判 %d 卷**" % (covered, uncovered))
json.dump({k:v for k,v in groups.items()}, open('data/_dup_fp_groups.json','w',encoding='utf-8'))
print("\n== 漏判样本（前 6 组）==")
n=0
for k,v in groups.items():
    miss=[r for r in v if not meta[r]['dup_of']]
    if len(miss)<1: continue
    print("\n组 %s  %d 卷:" % (k[:8], len(v)))
    for rid in v[:4]:
        m=meta[rid]
        print("   #%-6d %-38s %-3s %s 题%-3d 答%-3d %.1fMB dup=%s" % (rid, m['name'][:36], m['stage'] or '?', m['subject'] or '?', m['question_count'] or 0, ans[rid], (m['size'] or 0)/1048576, m['dup_of']))
    n+=1
    if n>=6: break
