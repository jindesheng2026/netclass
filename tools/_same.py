import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
rows=c.execute("select q.id,q.resource_id,q.stem,q.answer,r.subject from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=1 and q.answer is not null and length(trim(q.answer))>0").fetchall()
same=[r for r in rows if (r['stem'] or '').strip()==(r['answer'] or '').strip()]
print("原文完全相同（含IMG名）:",len(same),"题 /",len(set(r['resource_id'] for r in same)),"卷")
from collections import Counter
print(Counter(r['subject'] for r in same).most_common())
for r in same[:10]:
    print("  #%d 卷%d | %r"%(r['id'],r['resource_id'],(r['stem'] or '')[:70]))
