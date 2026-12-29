import sqlite3, re, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db')
W="""WHERE r.subject='数学' AND r.grade LIKE '%年级' AND r.dup_of IS NULL
       AND COALESCE(r.internal_only,0)=0 AND q.has_answer=1
       AND COALESCE(q.opts_bad,0)=0 AND COALESCE(q.cond_bad,0)=0"""
IMG=re.compile(r'【IMG:[^】]*】')
HOLE=re.compile(r'[\u4e00-\u9fa5，、]\s{2,}[\u4e00-\u9fa5，、]')
rows=c.execute("SELECT q.id,q.qtype,q.stem "+"FROM questions q JOIN resources r ON r.id=q.resource_id "+W).fetchall()
hit=[(i,qt) for i,qt,st in rows if len(HOLE.findall(IMG.sub('',st or '')))>=2]
print('池内',len(rows),' 题干含2处以上空格空洞:',len(hit))
print(collections.Counter(x[1] for x in hit))
