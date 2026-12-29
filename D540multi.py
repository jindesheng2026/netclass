# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,has_answer,stem,answer FROM questions WHERE pickable=1").fetchall()
multi=[]
for r in rows:
    stem=r['stem'] or ''
    n=stem.count('【答案】')
    if n>=2: multi.append((r['id'],r['rid'],n,r['answer'],len(stem)))
print('多【答案】条数',len(multi))
for m in multi: print(m)
db.close()
