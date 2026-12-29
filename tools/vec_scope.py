# -*- coding: utf-8 -*-
r"""vec_scope.py —— 矢量化检测的规模摸底"""
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
q = c.execute
print('全库待检PDF(脚本口径):',
      q("select count(*) from resources where ext='.pdf' and dup_of is null"
        " and question_count>=3 and parse_status in ('parsed','noanswer')").fetchone()[0])
print('池内有题的PDF卷:',
      q("select count(distinct r.id) from resources r join questions q on q.resource_id=r.id"
        " where q.pickable=1 and r.ext='.pdf' and r.dup_of is null").fetchone()[0])
print('池内PDF卷中、不在 pool_block 的:',
      q("""select count(distinct r.id) from resources r join questions q on q.resource_id=r.id
           where q.pickable=1 and r.ext='.pdf' and r.dup_of is null
             and not exists(select 1 from pool_block pb where pb.rid=r.id)""").fetchone()[0])
print('池内PDF题数:',
      q("select count(*) from questions q join resources r on r.id=q.resource_id"
        " where q.pickable=1 and r.ext='.pdf'").fetchone()[0])
print('池内题数(全部格式):', q("select count(*) from questions where pickable=1").fetchone()[0])
c.close()
