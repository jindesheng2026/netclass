# -*- coding: utf-8 -*-
"""逻辑审计 第二批：用临时表聚合，避免逐资源子查询"""
import sqlite3, time
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=90); c.text_factory = str; cur = c.cursor()
t0 = time.time()
def show(tag, val):
    print(f'[{tag}] {val}', flush=True)

cur.execute("drop table if exists _agg")
cur.execute("""create temp table _agg as
 select resource_id, count(*) n, sum(has_answer) ans,
        count(*) - count(distinct seq) seqdup,
        max(case when has_answer=0 then 1 else 0 end) has_miss,
        min(case when has_answer=1 then 1 else 0 end) has_ok
 from questions group by resource_id""")
show('卷数', cur.execute("select count(*) from _agg").fetchone()[0])
show('question_count不符', cur.execute("""select count(*) from resources r join _agg a on a.resource_id=r.id
 where coalesce(r.question_count,-1)<>a.n""").fetchone()[0])
show('answer_count不符', cur.execute("""select count(*) from resources r join _agg a on a.resource_id=r.id
 where coalesce(r.answer_count,-1)<>coalesce(a.ans,0)""").fetchone()[0])
show('seq重复的卷', cur.execute("select count(*) from _agg where seqdup>0").fetchone()[0])
show('同卷答案混杂的卷', cur.execute("select count(*) from _agg where has_miss=1 and has_ok=1").fetchone()[0])
show('全卷无答案的卷', cur.execute("select count(*) from _agg where coalesce(ans,0)=0").fetchone()[0])

show('重复题干(池内,>10字)题次', cur.execute("""select coalesce(sum(c-1),0) from
 (select count(*) c from questions where pickable=1 and length(trim(stem))>10 group by stem having count(*)>1)""").fetchone()[0])
show('重复题干组数', cur.execute("""select count(*) from
 (select stem from questions where pickable=1 and length(trim(stem))>10 group by stem having count(*)>1)""").fetchone()[0])

show('池内卷grade为空', cur.execute("""select count(distinct r.id) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and coalesce(trim(r.grade),'')=''""").fetchone()[0])
show('池内高中卷题目数', cur.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.grade like '%高%'""").fetchone()[0])
show('stage分布', cur.execute("select coalesce(stage,'<null>'),count(*) from resources group by 1 order by 2 desc limit 8").fetchall())
show('grade分布top', cur.execute("select coalesce(grade,'<null>'),count(*) from resources group by 1 order by 2 desc limit 10").fetchall())
show('科目×学段: 高中标记但初中科目', cur.execute("""select r.subject, r.grade, count(*) from resources r
 where r.stage like '%高中%' group by 1,2 order by 3 desc limit 8""").fetchall())
show('未标科目标记仍在池', cur.execute("select count(*) from questions where cond_reason='未标科目' and pickable=1").fetchone()[0])
show('cond_reason分布', cur.execute("select cond_reason,count(*) from questions where cond_bad=1 group by 1 order by 2 desc limit 10").fetchall())
show('kp_dict行数', cur.execute("select count(*) from kp_dict").fetchone()[0])
show('kp_dict与题不一致', cur.execute("""select count(*) from kp_dict d where not exists
 (select 1 from questions q join resources r on r.id=q.resource_id where q.kp=d.kp and coalesce(r.edition,'')=d.edition)""").fetchone()[0])
print('elapsed %.1fs' % (time.time() - t0))
