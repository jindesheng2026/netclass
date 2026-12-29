# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[153051,153193,153200,153597,1571924,1571509,1571549,1571615,77009,174575]
for qid in ids:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    stem=q['stem'] or ''
    has=bool(re.search(r'思路分析|名师详解|【详解】|【分析】|解析：|根据题意，',stem))
    print('='*70)
    print(qid,'rid',q['resource_id'],'stem_len',len(stem),'含详解段',has,'ana_len',len(q['analysis'] or ''))
    print(stem)
con.close()
