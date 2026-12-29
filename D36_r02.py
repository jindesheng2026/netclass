# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH,uri=1); c.row_factory=sqlite3.Row
# R02 judge_sql
rows=list(c.execute("""SELECT id,resource_id,qtype,answer FROM questions WHERE pickable=1 AND has_answer=1 AND
 (answer LIKE '%【知识点】%' OR answer LIKE '%【考点】%' OR answer LIKE '%解：%' OR answer LIKE '%答：%' OR answer LIKE '%易错提示%' OR answer LIKE '%我的好方法%' OR answer LIKE '%【考点定位】%')"""))
print('R02 在池宽口径:',len(rows))
flagged={r[0] for r in c.execute("SELECT qid FROM quality_flags WHERE flag='issue_r02' AND active=1")}
print('已挂 issue_r02 active:',len(flagged))
for q in rows:
    mark='已标' if q['id'] in flagged else '未标'
    print(mark,q['id'],'rid',q['resource_id'],q['qtype'],repr(q['answer'][:40]))
c.close()
