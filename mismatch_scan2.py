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
    m=re.match(r'^([A-D])\b',a.strip())
    return m.group(1) if m else ''
first_bad=[]; tail_only=[]; total=0
for r in db.execute("SELECT id,resource_id,answer,analysis FROM questions WHERE qtype='choice' AND pickable=1"):
    qid,rid,answer,ana=r
    if qid in gt or qid in mb or qid in ans or qid in EX: continue
    total+=1
    a=norm(answer)
    if not a: continue
    gs=LET.findall(ana or '')
    if not gs: continue
    if len(gs)==1:
        if gs[0]!=a: first_bad.append((qid,rid,a,gs[0],len(ana or ''),'单故选'))
    else:
        if gs[0]!=a:
            first_bad.append((qid,rid,a,gs[0],len(ana or ''),'多故选-首不符'))
        elif gs[-1]!=a:
            tail_only.append((qid,rid,a,gs[-1],len(ana or ''),'揉题连带'))
print('在池 choice(非护栏):',total)
print('首个故选≠answer 真候选:',len(first_bad),'  rid:',len({x[1] for x in first_bad}))
print('仅末个不符(揉题连带):',len(tail_only))
rc=collections.Counter(x[1] for x in first_bad)
print('真候选 rid top:',rc.most_common(10))
for x in first_bad[:30]: print(x)
db.close()
