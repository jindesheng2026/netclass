import sqlite3, os, csv
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id,r.name,r.ext,r.parse_status,coalesce(r.text_len,0),coalesce(r.path,''),coalesce(r.size,0)
 from resources r where r.is_calc=1 and coalesce(r.question_count,0)=0 and r.parse_status='failed'""").fetchall()
miss=[r for r in rows if not r[5] or not os.path.exists(r[5])]
print('failed 且无题', len(rows), '其中源文件不存在', len(miss))
print('text_len=0 的', sum(1 for r in rows if r[4]==0))
from collections import Counter
print('text_len 分布', Counter('0' if r[4]==0 else ('1-500' if r[4]<500 else ('500-3000' if r[4]<3000 else '>3000')) for r in rows))
print('ext', Counter(r[2] for r in rows))
print('--- 文件存在但 text_len=0 的样例')
for r in [x for x in rows if x[4]==0 and x[5] and os.path.exists(x[5])][:6]:
    print(r[0], r[2], r[6], r[1][:40], '|', r[5][:80])
print('--- 文件缺失样例')
for r in miss[:5]: print(r[0], r[1][:40], '|', r[5][:70])
