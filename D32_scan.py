# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
# 设问为选填比较符号
ask=re.compile(r'填[“"\s]*[＞＜＝=][”"\s、，或]|[＞＜＝=][”"\s]*、[”"\s]*[＝=＜＞][”"\s]*或[”"\s]*[＞＜＝=]')
# 比较位已填：字母/数字/式子 夹 ＞＜＝= 0/数字/字母
cmp=re.compile(r'[A-Za-z0-9\)）]\s*[＞＜＝=]\s*[0-9A-Za-z]')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer,pickable FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    s=q['stem'] or ''
    if ask.search(s) and cmp.search(s):
        rows.append(dict(qid=q['id'],rid=q['resource_id'],qt=q['qtype'],ans=q['answer'],stem=s[:130].replace(chr(10),' ')))
os.makedirs(r'E:\jin\netclass\scratch\D32',exist_ok=True)
p=r'E:\jin\netclass\scratch\D32\题干已填符号_候选.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys()) if rows else ['qid','rid','qt','ans','stem'])
    w.writeheader(); w.writerows(rows)
print('候选',len(rows),'落',p)
for r in rows[:40]:
    print('#%d rid%d [%s] ans=[%s] | %s'%(r['qid'],r['rid'],r['qt'],r['ans'],r['stem'][:80]))
db.close()
