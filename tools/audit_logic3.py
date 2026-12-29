# -*- coding: utf-8 -*-
"""逻辑审计 第三批：把关键异常做性质刻画"""
import sqlite3, time
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=90); c.text_factory = str; cur = c.cursor()
def show(t, v): print(f'[{t}] {v}', flush=True)

# A 答案非空但 has_answer=0
show('无标记有答案_池内', cur.execute("select count(*) from questions where has_answer=0 and pickable=1 and answer is not null and trim(answer)<>''").fetchone()[0])
show('无标记有答案_样本', cur.execute("select id,substr(stem,1,40),substr(answer,1,30) from questions where has_answer=0 and answer is not null and trim(answer)<>'' limit 5").fetchall())
show('无标记有答案_答案字符数分布', cur.execute("""select case when length(trim(answer))<=3 then '<=3'
 when length(trim(answer))<=10 then '4-10' else '>10' end k, count(*) from questions
 where has_answer=0 and answer is not null and trim(answer)<>'' group by k""").fetchall())

# B 重复题干
cur.execute("drop table if exists _dup")
cur.execute("""create temp table _dup as select stem, count(*) c, count(distinct resource_id) rc
 from questions where pickable=1 and length(trim(stem))>10 group by stem having count(*)>1""")
show('重复组数', cur.execute("select count(*) from _dup").fetchone()[0])
show('重复题次', cur.execute("select sum(c-1) from _dup").fetchone()[0])
show('跨卷重复组', cur.execute("select count(*) from _dup where rc>1").fetchone()[0])
show('跨卷重复题次', cur.execute("select sum(c-1) from _dup where rc>1").fetchone()[0])
show('组大小分布', cur.execute("""select case when c=2 then '2' when c<=4 then '3-4' when c<=10 then '5-10' else '>10' end k, count(*), sum(c-1)
 from _dup group by k order by 3 desc""").fetchall())
show('重复样本', cur.execute("""select d.c, d.stem, (select group_concat(r.name,' || ') from questions q join resources r on r.id=q.resource_id
 where q.stem=d.stem limit 3) from _dup d order by d.c desc limit 3""").fetchall())

# C 学段
show('池内学段分布', cur.execute("""select coalesce(nullif(trim(r.stage),''),'<空>') s, count(*), count(distinct r.id)
 from questions q join resources r on r.id=q.resource_id where q.pickable=1 group by s order by 2 desc""").fetchall())
show('池内学科top', cur.execute("""select r.subject, count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 group by 1 order by 2 desc limit 12""").fetchall())

# D 勾股按题型可用性
show('勾股_解答题有答案', cur.execute("select count(*) from questions where kp='勾股定理' and qtype='solve' and has_answer=1").fetchone()[0])
show('勾股_按版本答题可用', cur.execute("""select coalesce(nullif(r.edition,''),'<空>') e, count(*), sum(case when q.has_answer=1 then 1 else 0 end)
 from questions q join resources r on r.id=q.resource_id where q.kp='勾股定理' and q.qtype='solve' group by 1 order by 2 desc""").fetchall())

# E edition 空但卷名有版本词
show('edition空且卷名含版本词', cur.execute("""select count(*) from resources where coalesce(trim(edition),'')='' and (
 name like '%人教版%' or name like '%北师大%' or name like '%华师大%' or name like '%苏科%' or name like '%浙教%'
 or name like '%沪科%' or name like '%湘教%' or name like '%冀教%' or name like '%青岛%' or name like '%北京版%')""").fetchone()[0])

# F 池内题量按有无答案
show('池内带答案占比', cur.execute("select count(*), sum(has_answer), round(100.0*sum(has_answer)/count(*),1) from questions where pickable=1").fetchone())
