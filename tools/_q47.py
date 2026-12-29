import sqlite3, sys, os, collections
sys.path.insert(0, r'E:\jin\netclass\tools'); os.chdir(r'E:\jin\netclass\tools')
import fix_empty_subject as F
c=sqlite3.connect(F.DB, timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id, r.name, r.path from resources r where coalesce(trim(r.subject),'')=''
  and r.parse_status='parsed' and exists (select 1 from questions q where q.resource_id=r.id)""").fetchall()
agree=collections.Counter(); bad=[]
for rid,name,path in rows:
    hits=F.pick_by_path(name, path)
    if len(hits)!=1: continue
    stems=[r[0] for r in cur.execute("select stem from questions where resource_id=? order by id limit 40", (rid,))]
    subj,detail=F.pick_by_content(stems)
    k=(hits[0], subj)
    agree[k]+=1
    if subj and subj!=hits[0] and len(bad)<10: bad.append((rid, hits[0], subj, (name or '')[:30], detail))
print('路径依据 vs 内容判定（前 12 组）')
for k,v in agree.most_common(12): print('   ', k, v)
print('内容无结论的', agree.get((None,None),0)+sum(v for k,v in agree.items() if k[1] is None))
print('-- 冲突样例')
for b in bad: print('   ', b)
