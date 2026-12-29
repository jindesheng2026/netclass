# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[394688,226589,144464,152938,153600,1571168,1571427,1571468]
for qid in ids:
    q=con.execute("SELECT q.*,r.name,r.src_noans,r.is_answer_key,r.quality FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
    print('='*60)
    print(qid,'rid',q['resource_id'],q['qtype'],'ha',q['has_answer'],'src_noans',q['src_noans'],'key',q['is_answer_key'],'qual',q['quality'])
    print('  卷:',(q['name'] or '')[:45])
    print('  ans:',repr((q['answer'] or '')[:70]))
con.close()
