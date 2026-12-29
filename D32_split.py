# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
ask=re.compile(r'填[“"\s]*[＞＜＝=][”"\s、，或]|[＞＜＝=][”"\s]*、[”"\s]*[＝=＜＞][”"\s]*或[”"\s]*[＞＜＝=]')
cmp=re.compile(r'[A-Za-z0-9\)）]\s*[＞＜＝=]\s*[0-9A-Za-z]')
ans_nonempty=[]; ans_empty=0
for q in db.execute("SELECT id,resource_id,qtype,stem,answer,pickable FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    s=q['stem'] or ''
    if ask.search(s) and cmp.search(s):
        if (q['answer'] or '').strip():
            ans_nonempty.append(q)
        else:
            ans_empty+=1
print('ans在位',len(ans_nonempty),' ans空',ans_empty)
for q in ans_nonempty:
    print('#%d rid%d [%s] ans=[%s] | %s'%(q['id'],q['resource_id'],q['qtype'],q['answer'],(q['stem'] or '')[:100].replace(chr(10),' ')))
db.close()
