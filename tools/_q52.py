import sqlite3, sys, os
sys.path.insert(0, r'E:\jin\netclass\tools'); os.chdir(r'E:\jin\netclass\tools')
import fix_empty_subject as F
c=sqlite3.connect(F.DB, timeout=60); c.text_factory=str; cur=c.cursor()
# 第二轮写回的卷：subject 已写，且 id 不在第一批里；用 name/path 反推依据不可靠，改看「非数学/语文」的小科目
rows=cur.execute("""select r.id,r.name,r.subject,count(q.id) from resources r join questions q on q.resource_id=r.id
 where r.subject in ('生物','地理','历史','英语','物理') and r.mtime is not null group by r.id
 order by r.subject, 4 desc""").fetchall()
seen=set()
for rid,name,subj,n in rows:
    if rid in seen: continue
    seen.add(rid)
    if n>=10: print(subj, rid, '|', (name or '')[:50], '|', n)
