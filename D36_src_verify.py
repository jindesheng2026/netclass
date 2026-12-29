# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
for qid in [153600,152938,1571168,1571427,1571468,144464]:
    q=c.execute('SELECT stem,analysis,answer,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    fl=c.execute("SELECT flag,sev FROM quality_flags WHERE qid=? AND active=1",(qid,)).fetchall()
    tg=c.execute("SELECT tag FROM q_issue_tags WHERE qid=?",(qid,)).fetchall()
    leak=bool(re.search(r'思路分析|名师详解',q['stem'] or ''))
    print(qid,'stem混入详解' if leak else 'stem干净','| ha',q['has_answer'],'| ans=',repr(q['answer'][:30]),'| ana',len(q['analysis'] or ''),'| flags',[(f['flag'],f['sev']) for f in fl],'tags',[t['tag'] for t in tg])
c.close()
