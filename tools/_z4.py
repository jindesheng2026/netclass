import sqlite3, re
from collections import defaultdict
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select resource_id,id,trim(answer) a from questions
 where pickable=1 and length(trim(coalesce(answer,'')))>=10""").fetchall()
g=defaultdict(list)
for rid,qid,a in rows: g[(rid,a)].append(qid)
dup={k:v for k,v in g.items() if len(v)>=2}
vols=len({k[0] for k in dup}); qn=sum(len(v) for v in dup.values())
print('重复组',len(dup),'涉及卷',vols,'涉及题',qn)
ex=sorted(dup.items(), key=lambda x:-len(x[1]))[:6]
for (rid,a),ids in ex:
    print(' 卷',rid,'题',ids[:6],'| 答案:',re.sub(r'\s+',' ',a)[:60])
