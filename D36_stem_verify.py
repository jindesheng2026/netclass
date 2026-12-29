# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
ids=[153051,153193,153200,153597,1571924,1571509,1571549,1571615]
for qid in ids:
    q=c.execute('SELECT stem,analysis,answer FROM questions WHERE id=?',(qid,)).fetchone()
    stem=q['stem'] or ''; ana=q['analysis'] or ''
    leak=bool(re.search(r'思路分析|名师详解',stem))
    print(qid,'stem含详解' if leak else 'stem干净','| ana_len',len(ana),'| answer=',repr(q['answer']),'| stem尾:',stem[-30:])
c.close()
