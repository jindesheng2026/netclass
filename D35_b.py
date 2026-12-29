# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
re_banner=re.compile(r'题型[一二三四五六七八九十]|专题\s*\d|共\s*\d+\s*小题|第\s*\d+\s*讲|^\s*20\d\d\s')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    s=q['stem'] or ''
    if re_banner.search(s): rows.append(q)
print('B 桶',len(rows))
for q in rows[:60]:
    print('#%d rid%s [%s] ans=[%s]'%(q['id'],q['resource_id'],q['qtype'],q['answer']))
    print('   ',repr((q['stem'] or '')[:120]))
db.close()
