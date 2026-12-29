# -*- coding: utf-8 -*-
import os,sys,sqlite3,re,collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
gt={x[0] for x in db.execute('SELECT qid FROM golden_truth')}
mb={x[0] for x in db.execute('SELECT qid FROM manual_block')}
ans={x[0] for x in db.execute('SELECT question_id FROM answers')}
EX={1203066,1202862,1048129,143400,807060}
LET=re.compile(r'故选[：:]\s*([A-D])')
def norm(a):
    if not a: return ''
    a=a.strip()
    m=re.match(r'^([A-D])\b',a)
    return m.group(1) if m else ''
cand=[]; total_choice=0; guarded=0
for r in db.execute("SELECT id,resource_id,answer,analysis,options FROM questions WHERE qtype='choice' AND pickable=1"):
    qid,rid,answer,ana,opts=r
    if qid in gt or qid in mb or qid in ans or qid in EX:
        guarded+=1; continue
    total_choice+=1
    a=norm(answer)
    if not a: continue
    gs=[x for x in LET.findall(ana or '')]
    if not gs: continue
    if gs[-1]!=a:
        cand.append((qid,rid,a,gs[-1],len(ana or '')))
print('在池 choice(非护栏):',total_choice,'护栏排除:',guarded)
print('answer≠故选末字母 候选:',len(cand))
rc=collections.Counter(x[1] for x in cand)
print('涉及 rid:',len(rc),' 单 rid 题数 top10:',rc.most_common(10))
for x in cand[:20]:
    print(x)
db.close()
