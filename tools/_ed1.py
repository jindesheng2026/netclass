import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
print('== edition 分布（卷/题/可挑/带答案）')
for r in cur.execute("""select coalesce(nullif(trim(edition),''),'(空)') e, count(*), sum(question_count),
 sum((select count(*) from questions q where q.resource_id=resources.id)) nq
 from resources group by 1 order by 3 desc limit 12"""): print(r)
print('-- 按 edition 取题级')
for r in cur.execute("""select coalesce(nullif(trim(r.edition),''),'(空)') e, count(*) n,
 sum(q.pickable), sum(case when q.pickable=1 and q.has_answer=1 then 1 else 0 end)
 from questions q join resources r on r.id=q.resource_id group by 1 order by 2 desc limit 12"""): print(r)
print('== 高中（stage=高中）')
for r in cur.execute("""select count(*) 卷, sum(question_count) 题 from resources where stage='高中'"""): print(r)
for r in cur.execute("""select r.subject, count(distinct r.id) 卷, count(*) 题,
 sum(q.pickable), sum(case when q.pickable=1 and q.has_answer=1 then 1 else 0 end) 可练带答案
 from questions q join resources r on r.id=q.resource_id where r.stage='高中' group by 1 order by 3 desc"""): print(r)
print('== stage 分布（题级）')
for r in cur.execute("""select coalesce(r.stage,'(空)'), count(*), sum(q.pickable) from questions q join resources r on r.id=q.resource_id group by 1 order by 2 desc"""): print(r)
