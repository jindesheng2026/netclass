# -*- coding: utf-8 -*-
import sqlite3, sys, re, os
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
print('含「新增初中数学试卷」的资源：')
r = c.execute("SELECT COUNT(*) FROM resources WHERE path LIKE '%新增初中数学试卷%'").fetchone()[0]
print(' ', r)
print('含「七上数学」的资源：')
r = c.execute("SELECT COUNT(*) FROM resources WHERE path LIKE '%七上数学%'").fetchone()[0]
print(' ', r)
print('样例：')
for row in c.execute("SELECT id,path,name,question_count,answer_count,parse_status FROM resources "
                     "WHERE path LIKE '%七上数学%' LIMIT 8"):
    print(' ', row['id'], row['question_count'], row['answer_count'], row['parse_status'],
          (row['name'] or '')[:40], '|', (row['path'] or '')[-40:])
print('\n资料库根下（D:\\资料库）资源数：',
      c.execute("SELECT COUNT(*) FROM resources WHERE path LIKE 'D:%'").fetchone()[0])
