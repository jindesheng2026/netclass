import sqlite3,collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('=== edition 取值（全部）')
for r in cur.execute("select coalesce(nullif(trim(edition),''),'<空>') e,count(*) from resources group by e order by 2 desc limit 25"): print('  ',r)
print('=== 通用版/未标注版本 影响题数')
for v in ('通用版','通用','未标注版本'):
    print(' ',v, cur.execute("select count(*),sum(question_count) from resources where edition=?",(v,)).fetchone())
print('=== stage 分布（有题卷/题）')
for r in cur.execute("select coalesce(nullif(trim(stage),''),'<空>') s,count(*),sum(question_count) from resources where question_count>0 group by s order by 3 desc"): print('  ',r)
print('=== 池内题按学段')
for r in cur.execute("select coalesce(nullif(trim(r.stage),''),'<空>') s,count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 group by s order by 2 desc"): print('  ',r)
print('=== 答案非空但 has_answer=0')
print(cur.execute("select count(*) from questions where pickable=1 and has_answer=0 and length(trim(coalesce(answer,'')))>0").fetchone())
