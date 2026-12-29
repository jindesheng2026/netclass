# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
tags=['解题过程','分析','详解','思路分析','名师详解','解题步骤','解答','名师点睛','【分析】','【详解】','【思路']
# 在池题，stem 含标签
for t in ['【解题过程】','【分析】','【详解】','【思路分析】','【名师详解】','【解题步骤】']:
    n=db.execute("SELECT count(*) FROM questions WHERE pickable=1 AND stem LIKE ?",('%'+t+'%',)).fetchone()[0]
    print(t,n)
print('--- 无括号标签裸词 ---')
for t in ['解题过程','思路分析','名师详解']:
    n=db.execute("SELECT count(*) FROM questions WHERE pickable=1 AND stem LIKE ?",('%'+t+'%',)).fetchone()[0]
    print(t,n)
db.close()
