import sqlite3,re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
r=cur.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.pickable,q.has_answer,q.cond_reason,q.images,
 r.name,r.path,r.ext,r.stage,r.grade,r.subject,r.question_count
 from questions q join resources r on r.id=q.resource_id where q.id=1959166""").fetchone()
for k,v in zip(['id','rid','seq','qtype','stem','options','answer','analysis','pickable','has_answer','cond_reason','images','name','path','ext','stage','grade','subject','qc'],r):
    print(k,'=',repr(v)[:800])
print('=== 同卷')
for x in cur.execute("select id,seq,substr(replace(stem,char(10),' '),1,85),qtype,length(coalesce(answer,'')),pickable from questions where resource_id=? order by seq",(r[1],)):
    print(x)
