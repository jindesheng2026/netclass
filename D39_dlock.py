# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
# D盘卷统计
rows=con.execute("""SELECT q.resource_id, res.path, COUNT(*) c FROM questions q
 JOIN resources res ON res.id=q.resource_id
 WHERE res.path LIKE 'D:%' GROUP BY q.resource_id""").fetchall()
print('D盘资源卷数:',len(rows))
qtotal=0; exist=0; miss=0
miss_paths=set(); exist_paths=set()
for rid,path,c in rows:
    qtotal+=c
    if os.path.exists(path): exist+=c; exist_paths.add(path)
    else: miss+=c; miss_paths.add(path)
print('D盘题数:',qtotal,'可读题:',exist,'缺失题:',miss)
print('缺失卷数:',len(miss_paths))
# D盘是否存在
print('D:\\ 存在:',os.path.exists('D:\\'))
# 列 D 盘根
if os.path.exists('D:\\'):
    print(os.listdir('D:\\')[:20])
con.close()
