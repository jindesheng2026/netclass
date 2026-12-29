# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH)
# 库内循环小数答案样本: stem 含 循环小数 且 answer 非空
rows=c.execute("""SELECT id,answer,stem FROM questions
 WHERE stem LIKE '%循环小数%' AND answer<>'' AND answer NOT LIKE '%易错%'
 AND answer NOT LIKE '%考点定位%' AND answer NOT LIKE '%思路分析%' LIMIT 15""").fetchall()
for r in rows:
    print(r[0],'| ans=',repr(r[1][:40]),'| stem=',(r[2] or '')[:34].replace('\n',' '))
c.close()
