import sqlite3, sys, os
sys.path.insert(0, r'E:\jin\netclass\tools'); os.chdir(r'E:\jin\netclass\tools')
import fix_empty_subject as F
c=sqlite3.connect(F.DB, timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id, r.name, r.path from resources r where coalesce(trim(r.subject),'')=''
  and r.parse_status='parsed' and exists (select 1 from questions q where q.resource_id=r.id)""").fetchall()
buf={'语文':[], '数学':[]}
for rid,name,path in rows:
    hits=F.pick_by_path(name, path)
    if len(hits)==1 and hits[0] in buf and len(buf[hits[0]])<10:
        st=cur.execute("select stem from questions where resource_id=? order by id limit 1",(rid,)).fetchone()
        buf[hits[0]].append((rid, (name or '')[:34], (st[0] or '')[:60] if st else ''))
for k,v in buf.items():
    print('==',k)
    for x in v: print('   ', x)
