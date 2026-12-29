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
sym=re.compile(r'^[＞＜＝=<>．。\s]+$')
single=[]; multi=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer,pickable FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    s=q['stem'] or ''; a=(q['answer'] or '').strip()
    if ask.search(s) and cmp.search(s):
        if sym.match(a): single.append(q)
        elif a: multi.append(q)
print('单符号答案',len(single),' 多空/长答案',len(multi))
os.makedirs(r'E:\jin\netclass\scratch\D32',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D32\单符号_候选.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['qid','rid','qt','ans','stem'])
    for q in single: w.writerow([q['id'],q['resource_id'],q['qtype'],q['answer'],(q['stem'] or '').replace(chr(10),' ')])
for q in single:
    print('#%d rid%d ans=[%s] | %s'%(q['id'],q['resource_id'],q['answer'],(q['stem'] or '')[:90].replace(chr(10),' ')))
db.close()
