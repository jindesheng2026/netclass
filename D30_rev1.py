# -*- coding: utf-8 -*-
"""D30 族1 CLEAN 在池复核：输出题干/四选项/答案，判本体完整。"""
import sqlite3, os, sys, re, json, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
ans=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
tail=re.compile(r'\s*【\s*[\d\s]*\s*题?\s*答案(?:及解析|分析|版)?\s*】\s*[A-Za-z]?\s*[−-]?\s*$')
ann=re.compile(r'【\s*[\d\s]*\s*题?\s*答案')

for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,pickable,analysis FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    try: opts=json.loads(q['options'] or '[]')
    except: continue
    hit=[(i,o) for i,o in enumerate(opts) if ann.search(o)]
    if not hit: continue
    new=list(opts)
    frag=False; annleft=False
    for i,o in hit:
        no=tail.sub('',o); new[i]=no
        t=re.sub(r'【IMG:[^】]*】','',no).strip()
        if not t: frag=True
        if t.count('−')+t.count('-')>=3 or len(t)<=1: frag=True
        if ann.search(t): annleft=True
    if frag or annleft: continue
    print('#%d rid%s %s ans=%s'%(q['id'],q['resource_id'],q['qtype'],q['answer']))
    print('  题干:',(q['stem'] or '')[:70])
    for j,o in enumerate(new): print('   ',chr(65+j),o[:55])
    print()
db.close()
