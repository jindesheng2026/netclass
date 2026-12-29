import sqlite3,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=300); c.text_factory=str
FF=chr(0xFFFD)
rows=c.execute("select id,resource_id,stem,options,answer,analysis from questions").fetchall()
n=0; vol=set(); q=set(); per=collections.Counter()
for qid,rid,s,o,a,an in rows:
    t=(s or '')+(o or '')+(a or '')+(an or '')
    k=t.count(FF)
    if k: n+=k; vol.add(rid); q.add(qid); per[rid]+=k
print('库内 U+FFFD 字符 %d，卷 %d，题 %d' % (n,len(vol),len(q)))
print('字符最多的10卷:',[(r,per[r]) for r in sorted(per,key=lambda x:-per[x])[:10]])
