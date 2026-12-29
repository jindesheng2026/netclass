import sqlite3,os,json,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
rows=c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis,r.subject from questions q join resources r on r.id=q.resource_id where q.stem like '%.wmf%' or q.analysis like '%.wmf%' or q.answer like '%.wmf%' or q.options like '%.wmf%'").fetchall()
print("含 .wmf 的题:",len(rows))
from collections import Counter
print(Counter(r['subject'] for r in rows).most_common())
print("池内:",sum(1 for r in rows if c.execute("select pickable from questions where id=?",(r['id'],)).fetchone()[0]==1))
W=re.compile(r'【IMG:([^】]*\.wmf)】')
fld=Counter()
files=set()
for r in rows:
    for f in ('stem','options','answer','analysis'):
        for fn in W.findall(r[f] or ''):
            fld[f]+=1; files.add((r['resource_id'],fn))
print("字段分布",fld.most_common())
print("涉及 wmf 文件数:",len(files))
miss=0; tot=0
for rid,fn in list(files)[:2000]:
    p=os.path.join(r"E:\jin\netclass\data\media",str(rid),fn)
    if os.path.exists(p): tot+=os.path.getsize(p)
    else: miss+=1
print("抽样: 存在体积合计 %.1f MB, 缺失 %d"%(tot/1048576,miss))

