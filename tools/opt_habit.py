# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('--- options 为纯字母的题 ---')
for r in c.execute("select options, count(*) from questions where options like '%\"A\"%' and length(options) < 40 group by options order by count(*) desc limit 8"):
    print(r)
print('--- 有图且 options 为空的选择题 ---')
print(c.execute("select count(*) from questions where qtype='choice' and options='[]' and images != '[]'").fetchone())
print('--- 样本 ---')
for r in c.execute("select id,resource_id,options,images from questions where qtype='choice' and options='[]' and images!='[]' limit 3"):
    print(r)
c.close()
