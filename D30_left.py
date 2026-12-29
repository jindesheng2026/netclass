# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
ann=re.compile(r'【\s*[\d\s]*\s*题?\s*答案')
n=0
for q in db.execute("SELECT id,options,answer,pickable FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    try: opts=json.loads(q['options'] or '[]')
    except: continue
    hit=[o for o in opts if ann.search(o) and '【IMG:' not in o]
    if not hit: continue
    n+=1
    if n<=30: print('#%d ans=%s | %s'%(q['id'],q['answer'],hit[0][:70]))
print('在池文本残留题',n)
db.close()
