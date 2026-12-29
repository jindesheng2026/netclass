import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
q="""select coalesce(nullif(r.edition,''),'<未标版本>') ed, count(*) n,
 count(distinct r.id) vols, sum(case when q.has_answer=1 then 1 else 0 end) ans
 from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and q.stem like '%勾股%' group by 1 order by 2 desc"""
print('-- 池内「勾股」题按版本')
for r in cur.execute(q): print('  ', r)
print('-- 北师大/人教/华师大 的章节分布（池内含勾股）')
for r in cur.execute("""select r.edition, coalesce(r.book_term,'?'), coalesce(r.chapter,'?'), coalesce(r.unit,'?'), count(*)
 from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and q.stem like '%勾股%' and r.edition in ('北师大版','人教版','华师大版')
 group by 1,2,3,4 order by 1, 5 desc limit 20"""): print('  ', r)
