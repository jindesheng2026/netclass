# -*- coding: utf-8 -*-
import os,sqlite3,sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
rows=c.execute("""SELECT f.qid,f.rid,f.sev,q.answer,q.stem FROM quality_flags f
 LEFT JOIN questions q ON q.id=f.qid
 WHERE f.flag='issue_r02' AND f.active=1 ORDER BY f.qid""").fetchall()
print('issue_r02 active 总数:',len(rows))
for r in rows:
    print('-'*60)
    print(r['qid'],'rid',r['rid'],'sev',r['sev'],'ans=',repr((r['answer'] or '')[:40]))
c.close()
