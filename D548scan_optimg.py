# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 全库扫: options 内挂 IMG 图的候选(选项尾图多为答案/解析截图)
rows=db.execute("SELECT id,resource_id,qtype,stem,options,images,answer FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    opts=r['options'] or ''
    if '【IMG:' in opts:
        hit.append(r)
print('options 内挂 IMG 的题:',len(hit))
from collections import Counter
print('题型:',Counter(r['qtype'] for r in hit))
for r in hit[:30]:
    print('  #%d rid%s [%s] ans=%r'%(r['id'],r['resource_id'],r['qtype'],r['answer']))
db.close()
