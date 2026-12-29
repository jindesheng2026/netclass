# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,stem FROM questions WHERE pickable=1 AND stem LIKE '%学科网%'").fetchall()
print('学科网命中',len(rows))
for r in rows[:3]:
    print('='*55,f"#{r['id']}")
    for i,l in enumerate((r['stem'] or '').split('\n')): print(f"  {i:2}| {l[:60]}")
db.close()
