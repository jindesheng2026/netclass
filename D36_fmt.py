# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
n=0
for r in db.execute("SELECT answer FROM questions WHERE answer LIKE '%/%%' AND pickable=1 AND LENGTH(answer)<20 LIMIT 12"):
    print(repr(r[0])); n+=1
print('样本',n)
db.close()
