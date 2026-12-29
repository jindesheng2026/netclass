import sqlite3, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select q.id,q.qtype,q.stem,r.subject from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.subject in ('数学','物理','化学')""").fetchall()
ASK=re.compile(r'[？?]|（\s*）|\(\s*\)|_{2,}|求|计算|化简|证明|判断|则|下列|选择|填空|解方程|画出|作图|说明理由|画|表示|写出|列出|填|连|圈|涂|说一说|比一比|回答|列式|读')
CONCEPT=re.compile(r'定理|定律|公式|定义|方法|知识点|性质|概念|规律|口诀|步骤|内容')
bad=[r for r in rows if len(r[2].strip())<70 and not ASK.search(r[2]) and CONCEPT.search(r[2])]
print('R23 待出池', len(bad))
from collections import Counter
print(Counter(r[3] for r in bad))
for r in bad[:8]: print(r[0], '|', r[2][:56].replace('\n',' '))
import json
json.dump([r[0] for r in bad], open(r'E:\jin\netclass\data\export\_r23_ids.json','w'))
