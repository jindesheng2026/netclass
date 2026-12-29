# -*- coding: utf-8 -*-
import sqlite3, os, sys, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT * FROM questions WHERE id=1775339").fetchone()
if not q: print('不存在'); db.close(); sys.exit()
for k in q.keys():
    v=q[k]
    print('%s: %s'%(k,('' if v is None else str(v)[:300])))
print('='*80)
for t,col in [('golden','qid'),('answers','question_id'),('manual','qid')]:
    r=db.execute(f"SELECT COUNT(*) FROM {t} WHERE {col}=?",(1775339,)).fetchone()[0]
    print(t,'命中',r)
# 资源信息
r=db.execute("SELECT * FROM resources WHERE id=?",(q['resource_id'],)).fetchone()
if r:
    print('='*80)
    for k in r.keys(): print('res.%s: %s'%(k,str(r[k])[:200]))
db.close()
