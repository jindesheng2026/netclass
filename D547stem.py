# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
for q in [2268841,2270192,2270292,2268616]:
    r=db.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print('='*70,f"#{q} rid{r['resource_id']} qtype={r['qtype']} has={r['has_answer']}")
    print('STEM_FULL:',r['stem'])
    print('ANSWER:',repr(r['answer']))
    print('IMG:',json.loads(r['images'] or '[]'))
db.close()
