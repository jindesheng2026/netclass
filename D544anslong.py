# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,resource_id rid,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
cand=[r for r in rows if len((r['answer'] or '').strip())>60 and not (r['analysis'] or '').strip()]
print('ans_long_ana',len(cand))
for r in cand[:10]:
    print('='*55)
    print(f"#{r['id']} rid{r['rid']} [{r['qtype']}]")
    print('STEM:',repr((r['stem'] or '')[:80]))
    print('ANS :',repr((r['answer'] or '')[:150]))
db.close()
