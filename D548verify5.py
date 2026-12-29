# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in (2283832,2283848,2281671):
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    if not r: print(q,'已删除'); continue
    print('='*60,f"#{q} rid{r['resource_id']} has={r['has_answer']}")
    print(' STEM:',repr(r['stem']))
    print(' ANS :',repr(r['answer'])); print(' ANA :',repr(r['analysis'][:120]))
for q in (2268311,2273017):
    r=db.execute("SELECT id FROM questions WHERE id=?",(q,)).fetchone()
    print(q,'仍在库' if r else '已出池 ✓')
db.close()
