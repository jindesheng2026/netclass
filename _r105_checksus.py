# -*- coding: utf-8 -*-
import sqlite3, re, os
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
for qid in (2158651,1892508,1178121,2161899,1289692,2203037,863293):
    q=con.execute("SELECT id,stem,analysis,answer FROM questions WHERE id=?",(qid,)).fetchone()
    print('='*8,qid,'ans',(q['answer'] or '')[:10])
    print('STEM:',(q['stem'] or '')[:200])
    print('ANA :',(q['analysis'] or '')[:160])
con.close()
