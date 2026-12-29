import sqlite3,re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
r=c.execute("select id,name,path,subject,stage,grade,question_count,parse_msg from resources where id=737721").fetchone()
print('卷',r[0],r[1],'|',r[3],r[4],r[5],'题数',r[6])
print('path',r[2])
print('msg',(r[7] or '')[:120])
print('=== 25题现状')
FF=chr(0xFFFD)
for x in c.execute("select id,seq,qtype,stem,answer,pickable,cond_reason from questions where resource_id=737721 order by seq"):
    bad=[]
    s=x[3] or ''
    if FF in s: bad.append('FFFD%d'%s.count(FF))
    if '°' in s: bad.append('°%d'%s.count('°'))
    if bad: print('#%s seq%s %s [%s] pick=%s %s'%(x[0],x[1],x[2],','.join(bad),x[5],x[6] or ''))
    else: print('#%s seq%s %s pick=%s | %s'%(x[0],x[1],x[2],x[5],re.sub(r'\s+',' ',s)[:60]))
