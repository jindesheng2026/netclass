# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2268841,2272022,2270192,2270292,2268616]:
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*60,f"#{q} rid{r['resource_id']} [{r['qtype']}] ans={repr(r['answer'])} has={r['has_answer']}")
    print('STEM:',repr((r['stem'] or '')[:150]))
    print('ANA :',repr((r['analysis'] or '')[:150]))
    print('IMG :',repr((r['images'] or '')[:120]))
db.close()
