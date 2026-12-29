# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
re_sec=re.compile(r'题型[一二三四五六七八九十]|[一二三四五六七八九十]+、[^\n，。]{2,18}（共\s*\d+\s*小题|（共\s*\d+\s*小题[；;]共\s*\d+\s*分）')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    s=q['stem'] or ''
    m=re_sec.search(s)
    if m: rows.append((q,m))
print('真横幅',len(rows))
# 位置：首/中/尾
from collections import Counter
pos=Counter()
for q,m in rows:
    s=q['stem'] or ''
    if m.start()<=6: pos['head']+=1
    elif m.end()>=len(s)-6: pos['tail']+=1
    else: pos['mid']+=1
print('位置',dict(pos))
for q,m in rows[:50]:
    s=q['stem'] or ''
    print('#%d rid%s [%s] @%d'%(q['id'],q['resource_id'],q['qtype'],m.start()))
    print('   ',repr(s[:130]))
db.close()
