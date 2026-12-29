import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
# 三版册次按用户口径补齐（教材位明确）
for ed, term in (('北师大版','八年级上册'),('人教版','八年级下册'),('华师大版','八年级上册')):
    cur.execute("update kp_dict set term=?, note=note||'；册次按教材位（用户口径）' where kp='勾股定理' and edition=? and coalesce(term,'')=''",(term,ed))
c.commit()
print('-- kp_dict')
for r in cur.execute("select edition,term,chapter,vols,note from kp_dict where kp='勾股定理' order by vols desc limit 20"):
    print('  ', r)
print('-- 学科分布')
for r in cur.execute("""select r.subject, count(*) from questions q join resources r on r.id=q.resource_id where q.kp='勾股定理' and q.pickable=1 group by 1"""): print('  ', r)
