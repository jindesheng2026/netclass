import sqlite3, re, json
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
W="""WHERE r.subject='数学' AND r.grade LIKE '%年级' AND r.dup_of IS NULL
       AND COALESCE(r.internal_only,0)=0 AND q.has_answer=1
       AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0"""
rows=c.execute("SELECT q.id,q.qtype,q.stem "+"FROM questions q JOIN resources r ON r.id=q.resource_id "+W).fetchall()
print('池内题', len(rows))
END=re.compile(r'[。．.？?！!）)】」”"\s]$')
TAIL3=re.compile(r'[A-Z]$|[为是的在有及和与、，,（(]$')
susp=[]
for i,qt,st in rows:
    s=(st or '').strip()
    if len(s)<60: continue
    if not END.search(s):
        susp.append((i,qt,len(s),s[-40:]))
print('题干不以标点结尾（疑似截断）:', len(susp))
import collections
print(collections.Counter(x[1] for x in susp))
for x in susp[:8]: print('  #%d %s %d字 ...%s' % (x[0],x[1],x[2],x[3]))
