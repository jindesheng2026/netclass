# -*- coding: utf-8 -*-
import os,sqlite3,re,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
fixed=[153051,153193,153200,153597,1571924,1571509,1571549,1571615,153600,152938,1571168,1571427,1571468]
print('=== 本轮回填/剥离 13 题 ===')
for qid in fixed:
    q=c.execute('SELECT stem,analysis,answer,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    leak=bool(re.search(r'思路分析|名师详解',q['stem'] or ''))
    print(qid,'stem混入' if leak else 'OK','ha',q['has_answer'],'ans=',repr(q['answer'][:26]),'ana',len(q['analysis'] or ''))
print('\n=== 留档 issue_r02 active ===')
for r in c.execute("SELECT qid,rid,sev FROM quality_flags WHERE flag='issue_r02' AND active=1 ORDER BY qid"):
    print(r['qid'],'rid',r['rid'],'sev',r['sev'])
print('\n=== 本轮 q_review_log 计数 ===')
for code in ['D36-STEM-MOVE','D36-FIX-ANSWER','D36-HOLD-R02']:
    n=c.execute('SELECT count(*) FROM q_review_log WHERE code=?',(code,)).fetchone()[0]
    print(code,n)
c.close()
