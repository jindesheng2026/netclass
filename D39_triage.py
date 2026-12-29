# -*- coding: utf-8 -*-
import os, sys, sqlite3, csv, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
WRONG=[1851312,1851319,1851311,1851313,1851314,1851316,
 1857021,1860381,1901125,1901128,1946993,1947138,1947139,1961193,
 1858333,1879452,1881683,1881902,1914481,1946858,1946895,1947090,
 1950379,1950388,1951844,1952840,1960524,1960658,1964791,2228508]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
out=[]
for qid in WRONG:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: continue
    opts=json.loads(q['options']) if q['options'] else []
    ans=(q['answer'] or '').strip()
    ans_single=bool(re.fullmatch(r'[A-D]',ans))
    nopt=len(opts)
    # 选项非空文本
    opt_txt=[o for o in opts if (o or '').strip()]
    out.append(dict(qid=qid,rid=q['resource_id'],qtype=q['qtype'],ans=ans[:20],
        ans_single=ans_single,nopt=nopt,stem=q['stem'][:40]))
for r in out:
    print('#%s rid%s %s ans=%s 单字母=%s 选项%d | %s'%(r['qid'],r['rid'],r['qtype'],repr(r['ans']),r['ans_single'],r['nopt'],r['stem']))
# 按 rid 聚合
from collections import defaultdict
by=defaultdict(list)
for r in out: by[r['rid']].append(r['qid'])
print('\n按卷:')
for rid,ids in by.items(): print(' rid%s %d题 %s'%(rid,len(ids),ids))
with open(os.path.join(ROOT,'scratch','D39','D39_wrong_triage.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
con.close()
