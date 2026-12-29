import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
Q=re.compile(r'[？?=]|_{4,}|[（(]\s*[）)]|求|计算|下列|如图|已知|判断|选择|填|化简|解方程|分解因式')
with db.db() as c:
    rows=c.execute('select b.qid,b.rid,q.stem from _nextq_bak b join questions q on q.id=b.qid').fetchall()
bad=[r for r in rows if not Q.search(r[2] or '')]
print('截断后无题面标志',len(bad),'/',len(rows))
for r in bad[:12]:
    print(r[1],'|',(r[2] or '').replace('\n',' / ')[:90])
