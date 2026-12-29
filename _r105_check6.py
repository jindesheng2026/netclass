# -*- coding: utf-8 -*-
import sqlite3, re, sys
sys.path.insert(0,r'E:\jin\netclass')
from _r105_clean_all import clean_lines, CONCL, FRAG, LEAK
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
ids=(1872173,2203034,2210207,2210227,2211039,2210184)
for qid in ids:
    q=con.execute("SELECT analysis,answer FROM questions WHERE id=?",(qid,)).fetchone()
    old=q['analysis'] or ''
    new,hold=clean_lines(old)
    print('='*10,qid,'ans',(q['answer'] or '')[:14],'hold',hold)
    print('OLD:',old[:300])
    print('NEW:',new[:300])
    print('结论',bool(CONCL.search(new)),'残留',bool(LEAK.search(new)))
con.close()
