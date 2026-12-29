# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
# 找题干含 √ 且含 / 分式的正常题范式
n=0
for q in c.execute("SELECT id,stem FROM questions WHERE stem LIKE '%√%' AND stem LIKE '%/%' LIMIT 12"):
    print('#',q['id'],re.sub(r'\s+',' ',q['stem'])[:130]); n+=1
print('--- 含 mfrac/分式标记 ---')
for q in c.execute("SELECT id,stem FROM questions WHERE stem LIKE '%mfrac%' OR stem LIKE '%【分%' LIMIT 8"):
    print('#',q['id'],re.sub(r'\s+',' ',q['stem'])[:130])
c.close()
