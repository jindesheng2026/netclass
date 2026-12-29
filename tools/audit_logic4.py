# -*- coding: utf-8 -*-
"""审计第四批：卷级重复、版本对、学段矛盾"""
import sqlite3
DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=90); c.text_factory = str; cur = c.cursor()
def show(t, v): print(f'[{t}] {v}', flush=True)

show('dup_of非空卷', cur.execute("select count(*) from resources where dup_of is not null and dup_of<>''").fetchone()[0])
show('dup_of卷的池内题', cur.execute("""select count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.dup_of is not null and r.dup_of<>''""").fetchone()[0])
show('原卷版卷数', cur.execute("select count(*) from resources where name like '%原卷%'").fetchone()[0])
show('解析版卷数', cur.execute("select count(*) from resources where name like '%解析版%'").fetchone()[0])
show('原卷+解析同主题配对(粗算)', cur.execute("""select count(*) from resources a where a.name like '%原卷版%'
 and exists(select 1 from resources b where replace(b.name,'解析版','')=replace(a.name,'原卷版',''))""").fetchone()[0])
show('同名卷多份', cur.execute("select count(*) from (select name from resources group by name having count(*)>1)").fetchone()[0])
show('同名卷多份的卷数', cur.execute("select sum(c) from (select count(*) c from resources group by name having count(*)>1)").fetchone()[0])

show('cond_bad=1无reason', cur.execute("select count(*) from questions where cond_bad=1 and (cond_reason is null or trim(cond_reason)='')").fetchone()[0])
show('stage/grade矛盾(高中stage非高中年级)', cur.execute("""select count(*) from resources where stage='高中'
 and grade not in ('高一','高二','高三')""").fetchone()[0])
show('初中stage但高中年级', cur.execute("""select count(*) from resources where stage='初中' and grade in ('高一','高二','高三')""").fetchone()[0])
show('池内高中题按学科', cur.execute("""select r.subject,count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.stage='高中' group by 1 order by 2 desc""").fetchall())
show('池内小学题按学科', cur.execute("""select r.subject,count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and r.stage='小学' group by 1 order by 2 desc limit 6""").fetchall())
show('规则文档大小', cur.execute("select 1").fetchone()[0])
