import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print('-- 资源层 subject 取值分布（含空白/None）')
for r in cur.execute("select case when subject is null then '<NULL>' when trim(subject)='' then '<EMPTY>' else subject end s, count(*) from resources group by 1 order by 2 desc"):
    print('  ', r)
print('-- 池内题按资源 subject 分（原始值）')
for r in cur.execute("""select case when r.subject is null then '<NULL>' when trim(r.subject)='' then '<EMPTY>' else r.subject end s,
 count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 group by 1 order by 2 desc"""):
    print('  ', r)
print('-- 未标科目题涉及资源数 / 资源类型')
for r in cur.execute("""select count(distinct q.resource_id) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and coalesce(trim(r.subject),'')=''"""):
    print('   资源数', r)
for r in cur.execute("""select r.category, r.grade, count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and coalesce(trim(r.subject),'')='' group by 1,2 order by 3 desc limit 15"""):
    print('  ', r)
