import sys, os, re, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass\tools')
import qc_scan as Q
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
cur.execute("select q.id,q.qtype,q.stem,q.answer,r.subject,r.parse_status,r.name from questions q join resources r on r.id=q.resource_id where q.pickable=1")
n=0
for qid,qt,st,an,subj,ps,name in cur:
    if Q.SCOREMARK.search(st or ''):
        n+=1
        if n<=10: print('#%s [%s/%s] %s | 卷:%s' % (qid, subj, ps, (st or '')[:110].replace('\n',' '), name[:34]))
print('池内命中', n)
