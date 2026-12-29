import sqlite3
c = sqlite3.connect('data/app.db')
c.execute('PRAGMA busy_timeout=300000')
q = lambda s: c.execute(s).fetchone()[0]
print('hint            ', q("select count(*) from quality_flags where flag='formula_lost_hint'"))
print('sqrt_out(276)   ', q("select count(*) from quality_flags where flag='formula_lost' and source='sqrt_out'"))
print('pool            ', q("select count(*) from questions where pickable=1"))
print('hint&out_of_pool', q("select count(*) from quality_flags f join questions q on q.id=f.qid where f.flag='formula_lost_hint' and q.pickable=0"))
print('hint_distinct_rid', q("select count(distinct rid) from quality_flags where flag='formula_lost_hint'"))
