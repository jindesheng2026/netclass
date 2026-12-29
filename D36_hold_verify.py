# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
ids=[394688,226589,144464,152938,153600,1571168,1571427,1571468]
for qid in ids:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    f=con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid=? AND flag='issue_r02'",(qid,)).fetchone()
    t=con.execute("SELECT tag FROM q_issue_tags WHERE qid=? AND tag='answer_hold'",(qid,)).fetchone()
    print(qid,'ha',q['has_answer'],'ans=',repr((q['answer'] or '')[:30]),'flag',f['sev'] if f else None,f['active'] if f else None,'tag',t['tag'] if t else None)
con.close()
