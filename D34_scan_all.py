# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 斜体字母 行尾 \n 后接 = （公式跨行切段）
frag=re.compile(r'[𝐴-𝑍𝑎-𝑧]\n\s*=')
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
rows=db.execute("SELECT id,resource_id,pickable,stem,analysis,answer FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    n=len(frag.findall(r['stem'] or ''))+len(frag.findall(r['analysis'] or ''))
    if n: hit.append((r['id'],r['resource_id'],n,r['id'] in gold,r['id'] in answ,r['id'] in mb))
print('在池含跨行切段题',len(hit))
import collections
byrid=collections.Counter(x[1] for x in hit)
print('涉及卷',len(byrid),'top',byrid.most_common(10))
prot=[x for x in hit if x[3] or x[4] or x[5]]
print('护栏命中',len(prot),prot[:5])
for x in hit[:15]: print(x)
db.close()
