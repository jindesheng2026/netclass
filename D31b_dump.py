# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
pat=re.compile(r'[a-zA-Z]\^[a-zA-Z][²³¹⁰\d]?\s*[−−-]\d')
rows=[]
for q in db.execute("SELECT id,resource_id,qtype,sub,stem,options,answer,analysis,pickable FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    s=q['stem'] or ''
    if pat.search(s) and '^(' not in s:
        # 形态归类
        m=re.search(r'([a-zA-Z])\^([a-zA-Z][²³¹⁰\d]?\s*[−−-][^\s]*)',s)
        form=m.group(2) if m else '?'
        rows.append(q)
os.makedirs(r'E:\jin\netclass\scratch\D31',exist_ok=True)
p=r'E:\jin\netclass\scratch\D31\D31b_全字段.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['qid','rid','qt','ans','stem','analysis'])
    for q in rows:
        w.writerow([q['id'],q['resource_id'],q['qtype'],q['answer'],(q['stem'] or '').replace(chr(10),' '),(q['analysis'] or '').replace(chr(10),' ')])
print('dump',len(rows),p)
for q in rows:
    print('#%d rid%d [%s] ans=[%s]'%(q['id'],q['resource_id'],q['qtype'],q['answer']))
db.close()
