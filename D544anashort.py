# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
short=[r for r in rows if 0<len((r['analysis'] or '').strip())<=8]
print('ana_short',len(short))
from collections import Counter
c=Counter((r['analysis'] or '').strip() for r in short)
for v,n in c.most_common(15): print(n,repr(v))
print('--- 样本 ---')
for r in short[:6]:
    print('='*50); print(f"#{r['id']} [{r['qtype']}] ans={repr(r['answer'])} ana={repr(r['analysis'])}")
    print('STEM:',repr((r['stem'] or '')[:70]))
db.close()
