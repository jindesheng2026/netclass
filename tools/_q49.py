import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
print('池内', cur.execute("select count(*) from questions where pickable=1").fetchone()[0])
print('池内带答案', cur.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
print('池内空科目', cur.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and coalesce(trim(r.subject),'')=''""").fetchone()[0])
print('仍标未标科目', cur.execute("select count(*) from questions where cond_reason='未标科目'").fetchone()[0])
for r in cur.execute("""select r.subject, count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 group by 1 order by 2 desc"""):
    print('  ', r)
print('-- 本轮新回池的题（原 未标科目 现在池内）抽查')
for r in cur.execute("""select q.id, r.subject, r.grade, substr(q.stem,1,45) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.id in (53644, 15, 3554) limit 6"""):
    print('  ', r)
