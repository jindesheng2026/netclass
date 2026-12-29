# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

kw=re.compile(r'【分析】|【解答】|【解析】|分析：|解答：|解：|故答案为|∵|∴|综上|由题意|由图可知|根据.*可知|原式=')
buckets={'kw':[],'long_only':[]}
for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    ans=(q['answer'] or '').strip(); ana=(q['analysis'] or '').strip()
    if not (kw.search(ans) or len(ans)>=40): continue
    if kw.search(ans): buckets['kw'].append((q,ans,ana))
    else: buckets['long_only'].append((q,ans,ana))

for k,v in buckets.items():
    print('==== %s 共 %d'%(k,len(v)))
    # 题型分布 + analysis 空/非空
    from collections import Counter
    print(' 题型',Counter(x[0]['qtype'] for x in v))
    print(' ana空',sum(1 for x in v if not x[2]),'ana非空',sum(1 for x in v if x[2]))
    for q,ans,ana in v[:12]:
        print('  #%d rid%s [%s] ans[%d] ana[%d]'%(q['id'],q['resource_id'],q['qtype'],len(ans),len(ana)))
        print('   A:',repr(ans[:90]))
        print('   N:',repr(ana[:60]))
db.close()
