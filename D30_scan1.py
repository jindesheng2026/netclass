# -*- coding: utf-8 -*-
"""D30 族1 dry-run：选项尾答案标注剥离分层，不写库。"""
import sqlite3, os, sys, re, json, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
ans=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

# 尾部标注：【N题答案】/【答案】X / 【答案分析】/【答案及解析】/【答案版】
tail=re.compile(r'\s*【\s*[\d\s]*\s*题?\s*答案(?:及解析|分析|版)?\s*】\s*[A-Za-z]?\s*[−-]?\s*$')
ann=re.compile(r'【\s*[\d\s]*\s*题?\s*答案')
img=re.compile(r'【IMG:[^】]*】')

rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,pickable,analysis FROM questions"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    try: opts=json.loads(q['options'] or '[]')
    except: continue
    hit=[(i,o) for i,o in enumerate(opts) if ann.search(o)]
    if not hit: continue
    new=list(opts); changed=[]
    for i,o in hit:
        no=tail.sub('',o)
        if no!=o: new[i]=no; changed.append((i,o,no))
    # 剥后本体碎片度
    def frag(o):
        t=img.sub('',o).strip()
        if not t: return 'EMPTY'
        dash=t.count('−')+t.count('-')
        if dash>=3 or len(t)<=1: return 'FRAG'
        if ann.search(t): return 'ANNLEFT'
        return 'CLEAN'
    grades=[frag(n) for _,_,n in changed]
    grade='CLEAN' if grades and all(g=='CLEAN' for g in grades) else ('EMPTY' if 'EMPTY' in grades else ('FRAG' if 'FRAG' in grades else 'ANNLEFT'))
    rows.append(dict(qid=q['id'],rid=q['resource_id'],qt=q['qtype'],pick=q['pickable'],ans=q['answer'],
                     grade=grade,npick=q['pickable'],n=len(changed),
                     before=' || '.join(o for _,o,_ in changed)[:90],
                     after=' || '.join(n for _,_,n in changed)[:90]))

import collections
print('族1 总',len(rows),'在池',sum(1 for r in rows if r['pick']==1))
print(collections.Counter((r['pick'],r['grade']) for r in rows))
os.makedirs(r'E:\jin\netclass\scratch\D30',exist_ok=True)
p=r'E:\jin\netclass\scratch\D30\族1_opt_ann.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows:
    if r['pick']==1 and r['grade']=='CLEAN':
        print('CLEAN',r['qid'],'rid',r['rid'],'ans',r['ans'],'|',r['after'])
db.close()
