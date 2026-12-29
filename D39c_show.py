# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
DONE={1960658,1960524,1961193,1946858,1881683,1879452,1914481,1858333,1881902,1860381,
 1857021,1947090,1951844,1950379,1946895,1950388,1952840,1964791,1947138,1947139,
 2228508,1946993,1901125,1901128,1851311,1851312,1851313,1851314,1851316,1851319,
 1851315,1851317,1851318,1851320,1851322,2173895}
CONCEPT=['下列','属于','的是','个数','性质','定义','判断','错误的是','正确的是','下列各式','变形','分类','说法正确','说法错误','不属于']
MODEL=['设','根据题意','列方程组','解得','代入','由题意得','设该','设每','设甲','设乙']
APP=['设','甲乙','工人','速度','价格','购买','两人','两数','行程','路程','票价','分配','生产','加工','运输']
BRACE=re.compile(r'\{[a-z]\s*=')
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,analysis,answer FROM questions WHERE analysis IS NOT NULL AND length(analysis)>10").fetchall()
out=[]
for qid,rid,seq,qtype,stem,ana,ans in rows:
    if qid in DONE: continue
    stem=stem or ''; ana=ana or ''
    if not BRACE.search(ana): continue
    if any(k in stem for k in CONCEPT) and any(k in ana for k in MODEL) and not any(k in stem for k in APP):
        out.append((qid,rid,seq,qtype,ans,stem,ana))
print('L1',len(out))
START=int(sys.argv[1]) if len(sys.argv)>1 else 0
END=int(sys.argv[2]) if len(sys.argv)>2 else 40
for r in out[START:END]:
    qid,rid,seq,qtype,ans,stem,ana=r
    print('='*70)
    print(f'{qid} rid{rid} {qtype} ans={ans!r}')
    print('题:',stem[:90])
    print('析:',ana[:150].replace('\n',' '))
con.close()
