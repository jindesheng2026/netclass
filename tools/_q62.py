import sqlite3, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print('-- 数学池内按版本')
for r in cur.execute("""select coalesce(nullif(r.edition,''),'<空>'), count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.subject='数学' group by 1 order by 2 desc limit 12"""): print('  ', r)
print('-- 勾股题样例路径（北师大/人教/华师大各 3）')
for ed in ('北师大版','人教版','华师大版'):
    print(' *', ed)
    for r in cur.execute("""select distinct r.path from questions q join resources r on r.id=q.resource_id
      where q.pickable=1 and q.stem like '%勾股%' and r.edition=? limit 3""",(ed,)): print('    ', r[0][-95:])
print('-- chapter 取值形态（数学池内 top12）')
for r in cur.execute("""select cast(coalesce(r.chapter,'') as text) ch, count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.subject='数学' group by 1 order by 2 desc limit 12"""): print('  ', r)
