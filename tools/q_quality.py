# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('738216 quality:', c.execute("select quality from resources where id=738216").fetchone())
print('quality 分布:')
for r in c.execute("select case when quality is null then 'NULL' when quality=0 then '0' "
                   "when quality<45 then '<45' else '>=45' end k, count(*) from resources group by k"):
    print('  ', r)
print('\nquality=0 的卷里已 parsed 的:', c.execute(
    "select count(*) from resources where quality=0 and parse_status='parsed'").fetchone())
print('已 parsed 卷总数:', c.execute(
    "select count(*) from resources where parse_status='parsed'").fetchone())
c.close()
