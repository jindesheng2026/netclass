# -*- coding: utf-8 -*-
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
q = lambda s: c.execute(s).fetchone()[0]
print('fail 卷', q("select count(*) from resources where parse_msg like '%题对不上%' and parse_msg like '%fail%'"))
print('few_bad 卷', q("select count(*) from resources where parse_msg like '%few_bad%'"))
print('总卷', q('select count(*) from resources'))
print('有题卷', q('select count(*) from resources where question_count>0'))
print('fail 卷题量分布:')
for r in c.execute("select case when question_count<20 then 'a<20' when question_count<50 then 'b20-50' else 'c50+' end g, count(*) from resources where parse_msg like '%fail（%' group by g"):
    print('  ', r)
