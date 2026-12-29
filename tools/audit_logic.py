# -*- coding: utf-8 -*-
"""全库逻辑一致性审计（只读）：找互相矛盾的标记、口径不一、结构性缺口"""
import sqlite3, re, collections, time
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=90); c.text_factory = str; cur = c.cursor()
t0 = time.time()
def q1(sql, p=()):
    return cur.execute(sql, p).fetchone()
def show(tag, val):
    print(f'[{tag}] {val}', flush=True)

# 1 标记互斥
show('cond_bad=1 仍在池', q1("select count(*) from questions where cond_bad=1 and pickable=1")[0])
show('opts_bad=1 仍在池', q1("select count(*) from questions where opts_bad=1 and pickable=1")[0])
show('有答案但答案空', q1("select count(*) from questions where has_answer=1 and (answer is null or trim(answer)='')")[0])
show('答案非空但 has_answer=0', q1("select count(*) from questions where has_answer=0 and answer is not null and trim(answer)<>''")[0])
show('池内空科目', q1("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and coalesce(trim(r.subject),'')=''")[0])

# 2 知识点
show('kp非空但非数学', q1("select count(*) from questions q join resources r on r.id=q.resource_id where q.kp is not null and q.kp<>'' and r.subject<>'数学'")[0])
show('kp覆盖率(数学池)', q1("select round(100.0*sum(case when q.kp is not null and q.kp<>'' then 1 else 0 end)/count(*),2) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学'")[0])
show('勾股kp但题干无勾股', q1("select count(*) from questions where kp='勾股定理' and stem not like '%勾股%'")[0])
show('题干含勾股但无kp(数学池)', q1("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and r.subject='数学' and q.stem like '%勾股%' and (q.kp is null or q.kp='')")[0])
show('勾股kp题型分布', cur.execute("select qtype,count(*) from questions where kp='勾股定理' group by 1").fetchall())

# 3 版本字段口径
show('edition分布', cur.execute("select coalesce(edition,'<null>'),count(*) from resources group by 1 order by 2 desc limit 12").fetchall())
show('edition近义:通用', q1("select count(*) from resources where edition='通用'")[0])
show('edition近义:未标注版本', q1("select count(*) from resources where edition='未标注版本'")[0])
show('鲁教版 vs 五四制', cur.execute("select edition,count(*) from resources where edition like '鲁教%' group by 1").fetchall())
show('路径有版本词但edition空', q1("""select count(*) from resources where coalesce(trim(edition),'')='' and (
 path like '%人教版%' or path like '%北师大%' or path like '%华师大%' or path like '%苏科%' or path like '%浙教%' or path like '%沪科%' or path like '%湘教%' or path like '%冀教%' or path like '%青岛%' or path like '%北京版%' or path like '%鲁教%')""")[0])

# 4 计数一致
show('question_count不符卷数', q1("""select count(*) from resources r where exists(select 1 from questions q where q.resource_id=r.id)
 and r.question_count <> (select count(*) from questions q where q.resource_id=r.id)""")[0])
show('answer_count不符卷数', q1("""select count(*) from resources r where exists(select 1 from questions q where q.resource_id=r.id)
 and r.answer_count <> (select count(*) from questions q where q.resource_id=r.id and q.has_answer=1)""")[0])

# 5 卷内结构
show('seq重复的卷', q1("select count(*) from (select resource_id from questions group by resource_id,seq having count(*)>1)")[0])
show('同卷答案混杂', q1("""select count(*) from (select resource_id from questions group by resource_id
 having sum(has_answer)>0 and sum(1-has_answer)>0)""")[0])
show('池内重复题干', q1("select count(*) from (select stem from questions where pickable=1 and length(trim(stem))>10 group by stem having count(*)>1)")[0])
show('池内重复题次', q1("select sum(c-1) from (select count(*) c from questions where pickable=1 and length(trim(stem))>10 group by stem having count(*)>1)")[0])

# 6 学段/学科
show('grade为空(池内)', q1("select count(distinct r.id) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and coalesce(trim(r.grade),'')=''")[0])
show('高中卷混在池', q1("select count(*) from questions q join resources r on r.id=q.resource_id where q.pickable=1 and (r.grade like '%高%')")[0])
show('stage分布', cur.execute("select coalesce(stage,'<null>'),count(*) from resources group by 1 order by 2 desc limit 8").fetchall())

# 7 未标科目残留
show('未标科目标记仍在池', q1("select count(*) from questions where cond_reason='未标科目' and pickable=1")[0])
show('未标科目题数(全部)', q1("select count(*) from questions where cond_reason='未标科目'")[0])
print('elapsed %.1fs' % (time.time() - t0))
