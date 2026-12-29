import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('== has_answer=0 但 answer 非空，按答案长度分段')
for r in cur.execute("""select case when length(trim(answer))=0 then '0空'
  when length(trim(answer))<=3 then '1_<=3'
  when length(trim(answer))<=10 then '2_4-10'
  when length(trim(answer))<=40 then '3_11-40'
  else '4_>40' end k, count(*), sum(pickable)
  from questions where coalesce(has_answer,0)=0 and length(trim(coalesce(answer,'')))>0 group by 1 order by 1"""): print(r)
print('== pickable 分布')
print(cur.execute("select sum(pickable),count(*) from questions where coalesce(has_answer,0)=0 and length(trim(coalesce(answer,'')))>0").fetchone())
print('== 典型脏答案 top20 (<=3字)')
for r in cur.execute("""select answer,count(*) from questions where coalesce(has_answer,0)=0 and length(trim(coalesce(answer,'')))>0 and length(trim(answer))<=3 group by 1 order by 2 desc limit 20"""): print(r)
