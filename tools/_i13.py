import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
bad=[r for r in cur.execute("select seq,pickable from questions where resource_id=738486 order by seq") if r[1]!=1]
print('738486 未进池：', bad if bad else '无，25 题全可挑')
print('物化池', cur.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('带答案', cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and q.has_answer=1").fetchone()[0])
import pick_rules, db
w=' AND '.join(pick_rules.QUERY_WHERE)+' AND '+pick_rules.stage_where(('小学','初中'))
print('学段切池后', db.q1("select count(*) c from questions q join resources r on r.id=q.resource_id where "+w)['c'])
